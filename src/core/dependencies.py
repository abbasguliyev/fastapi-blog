from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.security import decode_token

from user.crud import UserCrud
from user.exceptions import ForbiddenException

oauth2_schema = OAuth2PasswordBearer(tokenUrl="/auth/login")

bearer_scheme = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme), db: AsyncSession = Depends(get_db)):
    try:
        user_id = decode_token(credentials.credentials)
    except:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = await UserCrud(db=db).get_user_by_id(user_id=user_id)
    return user

async def get_admin_user(user = Depends(get_current_user)):
    if not user.is_admin:
        raise ForbiddenException()
    return user

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db)
):
    try:
        user_id = decode_token(credentials.credentials)
    except:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = await UserCrud(db=db).get_user_by_id(user_id=user_id)
    return user