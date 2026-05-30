from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from user.schemas import UserResponse, UserRegister, UserFilter, UserLogin, UserUpdate, PaginationFilter, UserRegisterResponse
from user.services import UserService
from core.database import get_db
from core.dependencies import get_admin_user, get_current_user
from core.schemas import PaginatedResponse

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/register", response_model=UserRegisterResponse)
async def register(user_data: UserRegister, db: AsyncSession = Depends(get_db)):
    return await UserService(db).register_user(user_data)

@router.post("/login")
async def login(user_data: UserLogin, db: AsyncSession = Depends(get_db)):
    return await UserService(db).login_user(user_data)

@router.get("/", response_model=PaginatedResponse)
async def get_users(filters: UserFilter = Depends(),  db: AsyncSession = Depends(get_db)):
    return await UserService(db).get_all_users(filters)

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    return await UserService(db).get_user_by_id(user_id)

@router.delete("/{user_id}")
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    is_deleted = await UserService(db).delete_user(user_id=user_id)
    if is_deleted:
        return {"detail": "User successfully deleted..."}
    
@router.put("/{user_id}", response_model=UserRegisterResponse)
async def update_user(user_id: int, user_data: UserUpdate, db: AsyncSession = Depends(get_db), current_user = Depends(get_current_user)):
    return await UserService(db).update_user(current_user=current_user, user_id=user_id, user_data=user_data)
