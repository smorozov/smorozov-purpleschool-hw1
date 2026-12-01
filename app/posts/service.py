from typing import Annotated

from fastapi import Depends

from app.posts.model import Post
from app.posts.repository import PostRepository, PostRepositoryDeps
from app.posts.schema import PostCreateRequest, PostUpdateRequest, PostListRequestParams


class PostService:
    def __init__(self, repository: PostRepository):
        self.repository = repository

    async def get_post_by_id(self, post_id: int) -> Post | None:
        return await self.repository.get_by_id(post_id)

    async def create(self, data: PostCreateRequest) -> Post:
        post = Post(content=data.content)
        return await self.repository.save(post)

    async def update(self, post_id: int, data: PostUpdateRequest) -> Post | None:
        post = await self.repository.get_by_id(post_id)
        if post is None:
            return None
        patch = data.model_dump(exclude_unset=True)
        for field, value in patch.items():
            setattr(post, field, value)

        return await self.repository.save(post)

    async def delete(self, post_id: int) -> bool:
        post = await self.repository.get_by_id(post_id)
        if post is not None:
            await self.repository.delete(post)
            return True
        return False

    async def soft_delete(self, post_id: int) -> bool:
        post = await self.repository.get_by_id(post_id)
        if post is None:
            return False
        post.is_deleted = True
        await self.repository.save(post)
        return True

    async def list(self, list_params: PostListRequestParams) -> tuple[list[Post], int]:
        return await self.repository.list(offset=list_params.offset, limit=list_params.limit)

    async def like_post(self, post_id: int) -> Post | None:
        post = await self.repository.get_by_id(post_id)
        if post is None:
            return None
        post.likes_count = post.likes_count + 1
        return await self.repository.save(post)

def get_post_service(repository: PostRepositoryDeps) -> PostService:
    return PostService(repository)


PostServiceDeps = Annotated[PostService, Depends(get_post_service)]
