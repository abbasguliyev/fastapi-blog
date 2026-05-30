from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete, desc
from sqlalchemy.orm import selectinload
from core.security import hash_password
from user.models import User
from user.schemas import UserFilter, UserRegister, UserUpdate

class UserCrud():
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_users(self, filter: UserFilter) -> list[User]:
        stmt = select(User).options(selectinload(User.blogs))
        if filter.full_name is not None:
            full_name_expr = func.concat(User.first_name, " ", User.last_name)
            stmt = stmt.where(full_name_expr.ilike(f"%{filter.full_name}%"))
        if filter.email is not None:
            stmt = stmt.where(User.email == filter.email)
        if filter.is_active is not None:
            stmt = stmt.where(User.is_active == filter.is_active)
        if filter.last_id:
            stmt = stmt.where(User.id < filter.last_id)

        stmt = stmt.limit(filter.limit).order_by(desc(User.created_at))

        result = await self.db.scalars(stmt)
        users = result.all()
        return users

    async def get_user_by_id(self, user_id: int) -> User | None:
        stmt = select(User).where(User.id == user_id).options(selectinload(User.blogs))
        result = await self.db.scalars(stmt)
        return result.first()
    
    async def get_user_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        result = await self.db.scalars(stmt)
        user = result.first()
        return user
    
    async def create_user(self, user_data: UserRegister) -> User:
        user = User(
            first_name = user_data.first_name,
            last_name = user_data.last_name,
            email = user_data.email,
            hashed_password = hash_password(user_data.password)
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user
    
    async def update_user(self, user_id: int, user_data: UserUpdate) -> User:
        user = await self.get_user_by_id(user_id)
        for k, v in user_data.model_dump(exclude_none=True).items():
            setattr(user, k, v)
        await self.db.commit()
        await self.db.refresh(user)
        return user
    
    async def delete_user(self, user_id: int) -> bool:
        stmt = delete(User).where(User.id == user_id)
        await self.db.execute(stmt)
        await self.db.commit()
        return True
