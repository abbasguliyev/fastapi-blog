from fastapi import UploadFile
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from blog.crud import BlogCrud
from blog.models import Blog
from blog.exceptions import BlogNotFoundException, BlogUnauthorizedException
from blog.schemas import BlogFilter, BlogUpdate, BlogResponse
from core.schemas import PaginatedResponse
from core.cache import get_cache, set_cache, delete_cache_pattern
from user.models import User

async def save_image(image: UploadFile) -> str:
    extension = image.filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{extension}"
    path = f"media/blogs/{filename}"
    with open(path, "wb") as f:
        f.write(await image.read())
    return path

class BlogService:
    def __init__(self, db: AsyncSession):
        self.crud = BlogCrud(db=db)

    async def get_all_blogs(self, filters: BlogFilter) -> PaginatedResponse:
        cache_key = f"blogs:{filters.limit}:{filters.last_id}:{filters.title}:{filters.user_id}"

        cached = await get_cache(cache_key)
        if cached:
            return cached
        
        blogs = await self.crud.get_all_blogs(filter=filters)
        next_cursor = blogs[-1].id if blogs and len(blogs) == filters.limit else None
        data = [BlogResponse.model_validate(blog) for blog in blogs]
        response = PaginatedResponse(data=data, next_cursor=next_cursor)
        await set_cache(cache_key, response.model_dump(), expire=60)
        return response
    
    async def get_blog_by_id(self, blog_id: int) -> Blog:
        blog = await self.crud.get_blog_by_id(blog_id=blog_id)
        if blog is None:
            raise BlogNotFoundException()
        return blog
    
    async def create_blog(self, current_user, title: str, content: str, image: UploadFile) -> Blog:
        if image is None:
            image_path = None
        else:
            image_path = await save_image(image)
        blog = await self.crud.create_blog(title=title, content=content, image_path=image_path, user_id = current_user.id)
        await delete_cache_pattern("blogs:*")
        return blog

    async def update_blog(self, current_user: User, blog_id: int, blog_data: BlogUpdate) -> Blog:
        blog = await self.get_blog_by_id(blog_id=blog_id)
        if blog.user_id != current_user.id:
            raise BlogUnauthorizedException()
        blog = await self.crud.update_blog(blog_id=blog_id, blog_data=blog_data)
        await delete_cache_pattern("blogs:*")
        return blog
    
    async def delete_blog(self, current_user: User, blog_id: int) -> bool:
        blog = await self.get_blog_by_id(blog_id=blog_id)
        if blog.user_id != current_user.id:
            raise BlogUnauthorizedException()
        response = await self.crud.delete_blog(blog_id=blog.id)
        await delete_cache_pattern("blogs:*")
        return response