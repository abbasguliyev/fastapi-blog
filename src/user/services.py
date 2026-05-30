from sqlalchemy.ext.asyncio import AsyncSession

from core.security import verify_password, create_access_token, create_refresh_token
from core.schemas import PaginatedResponse

from user.crud import UserCrud
from user.models import User
from user.schemas import UserFilter, UserRegister, UserUpdate, UserLogin, UserResponse
from user.exceptions import UserAlredyExistsException, BadRequest, ForbiddenException, InvalidCredentials, UserNotFoundException
from user.tasks import send_welcome_email

class UserService():
    def __init__(self, db: AsyncSession):
        self.crud = UserCrud(db=db)

    async def register_user(self, user_data: UserRegister):
        existing = await self.crud.get_user_by_email(email=user_data.email)
        if existing:
            raise UserAlredyExistsException()
        user = await self.crud.create_user(user_data)
        send_welcome_email.delay(email=user.email, first_name=user.first_name)
        return user


    async def login_user(self, user_data: UserLogin):
        user = await self.crud.get_user_by_email(email=user_data.email)
        if not user:
            raise UserNotFoundException()
        if not verify_password(user_data.password, user.hashed_password):
            raise InvalidCredentials()
        return {
            "access_token": create_access_token(user.id),
            "refresh_token": create_refresh_token(user.id),
            "user_data": {
                "first_name": user.first_name,
                "last_name": user.last_name,
                "email": user.email,
            }
        }
    
    async def update_user(self, current_user: User, user_id: int, user_data: UserUpdate):
        user = await self.crud.get_user_by_id(user_id=user_id)
        if not user:
            raise UserNotFoundException()
        if user.id != current_user.id:
            raise ForbiddenException()
        return await self.crud.update_user(user_id, user_data)
    
    async def delete_user(self, user_id):
        user = await self.crud.get_user_by_id(user_id=user_id)
        if not user:
            raise UserNotFoundException()
        return await self.crud.delete_user(user_id)
    
    async def get_all_users(self, filters: UserFilter):
        users = await self.crud.get_all_users(filters)
        data = [
            UserResponse(**user.__dict__, blog_count=len(user.blogs))
            for user in users
        ]
        next_cursor = users[-1].id if users and len(users) == filters.limit else None
        return PaginatedResponse(data = data, next_cursor = next_cursor)
    
    async def get_user_by_id(self, user_id):
        user = await self.crud.get_user_by_id(user_id=user_id)
        data = UserResponse(**user.__dict__, blog_count=len(user.blogs))
        if not user:
            raise UserNotFoundException()
        return user
    
    async def get_user_by_email(self, email):
        user = await self.crud.get_user_by_email(email=email)
        if not user:
            raise UserNotFoundException()
        return user
    
