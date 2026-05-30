from fastapi import APIRouter, Depends, Form, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from blog.services import BlogService
from blog.schemas import BlogFilter, BlogResponse, BlogUpdate

from core.database import get_db
from core.dependencies import get_admin_user, get_current_user
from core.schemas import PaginatedResponse


router = APIRouter(prefix="/blogs", tags=["blogs"])

@router.get("/", response_model=PaginatedResponse)
async def get_all_blogs(filters: BlogFilter = Depends(), db: AsyncSession = Depends(get_db)):
    return await BlogService(db).get_all_blogs(filters=filters)

@router.get("/{blog_id}", response_model=BlogResponse)
async def get_blog_by_id(blog_id: int, db: AsyncSession = Depends(get_db)):
    return await BlogService(db).get_blog_by_id(blog_id=blog_id)

@router.post("/", response_model=BlogResponse)
async def create_blog(
    title: str = Form(...),
    content: str = Form(...),
    image: UploadFile = File(None),
    current_user = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db)
):
    return await BlogService(db).create_blog(
        current_user=current_user,
        title=title, content=content, image=image
    )

@router.put("/{blog_id}", response_model=BlogResponse)
async def update_blog(blog_id: int, blog_data: BlogUpdate, current_user = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await BlogService(db).update_blog(current_user=current_user, blog_id=blog_id, blog_data=blog_data)

@router.delete("/{blog_id}")
async def delete_blog(blog_id: int, current_user = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await BlogService(db).delete_blog(current_user=current_user, blog_id=blog_id)
    if result:
        return {"detail": "Blog successfully deleted..."}