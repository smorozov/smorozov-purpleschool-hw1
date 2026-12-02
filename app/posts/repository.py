import logging
from typing import Annotated

from fastapi import Depends
from sqlalchemy import select, update
from sqlalchemy.sql.functions import count

from app.core.db import DbSessionDeps
from app.posts.model import Post

logger = logging.getLogger(__name__)

class PostRepository:
    def __init__(self, session: DbSessionDeps):
        self.session = session

    async def get_by_id(self, post_id: int) -> Post | None:
        query = select(Post).where(Post.id==post_id, Post.is_deleted.is_(False))
        return (await self.session.execute(query)).scalar_one_or_none()

    async def save(self, post: Post) -> Post:
        self.session.add(post)
        await self.session.commit()
        await self.session.refresh(post)
        return post

    async def delete(self, post: Post) -> None:
        await self.session.delete(post)
        await self.session.commit()

    async def list(self, offset: int = 0, limit: int = 20) -> tuple[list[Post], int]:
        count_query = select(count()).select_from(Post).where(Post.is_deleted==False)
        # count_query = count_query.offset(offset).limit(limit)
        query = select(Post).where(Post.is_deleted==False)

        total_result = await self.session.execute(count_query)
        total = total_result.scalar_one()

        query = query.order_by(Post.created_at).offset(offset).limit(limit)

        result = await self.session.execute(query)
        posts = list(result.scalars().all())
        return posts, total

    async def increment_likes(self, post: Post) -> Post:
        update_query = update(Post).where(Post.id == post.id, Post.is_deleted.is_(False)).values(
            likes_count=Post.likes_count + 1).returning(Post)
        await self.session.execute(update_query)
        await self.session.commit()
        await self.session.refresh(post)
        return post

def get_post_repository(session: DbSessionDeps) -> PostRepository:
    return PostRepository(session)


PostRepositoryDeps = Annotated[PostRepository, Depends(get_post_repository)]
