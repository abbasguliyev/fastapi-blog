from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select, asc

from blog.models import Blog
from blog.schemas import BlogFilter, BlogUpdate

class BlogCrud:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_blogs(self, filter: BlogFilter) -> list[Blog]:
        stmt = select(Blog).options(selectinload(Blog.author))
        if filter.title:
            stmt = stmt.where(Blog.title.ilike(f"%{filter.title}%"))
        if filter.user_id:
            stmt = stmt.where(Blog.user_id == filter.user_id)
        if filter.last_id:
            stmt = stmt.where(Blog.id > filter.last_id)
        stmt = stmt.limit(filter.limit).order_by(asc(Blog.created_at))

        result = await self.db.scalars(stmt)
        blogs = result.all()
        return blogs
    
    async def get_blog_by_id(self, blog_id: int) -> Blog | None:
        blog = await self.db.get(Blog, blog_id)
        if not blog:
            return None
        return blog
    
    async def create_blog(self, title: str, content: str, image_path: str, user_id: int) -> Blog:
        blog = Blog(title=title, content=content, image=image_path, user_id = user_id)
        self.db.add(blog)
        await self.db.commit()
        await self.db.refresh(blog)
        return blog
    
    async def update_blog(self, blog_id: int, blog_data: BlogUpdate) -> Blog | None:
        blog = await self.db.get(Blog, blog_id)
        if not blog:
            return None
        for k, v in blog_data.model_dump(exclude_none=True).items():
            setattr(blog, k, v)
        await self.db.commit()
        await self.db.refresh(blog)
        return blog
    
    async def delete_blog(self, blog_id: int) -> bool | None:
        blog = await self.db.get(Blog, blog_id)
        if blog is None:
            return None
        await self.db.delete(blog)
        await self.db.commit()
        return True
