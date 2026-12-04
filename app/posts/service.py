from typing import Annotated

from fastapi import Depends, HTTPException

from app.posts.model import Post
from app.posts.repository import PostRepository, PostRepositoryDeps
from app.posts.schema import PostCreateRequest, PostUpdateRequest, PostListRequestParams, PostReplyRequest

class PostService:
    def __init__(self, repository: PostRepository):
        self.repository = repository

    async def get_post_by_id(self, post_id: int) -> tuple[Post, list[Post]]:
        post = await self.repository.get_by_id(post_id)
        if post is None:
            raise HTTPException(status_code=404, detail="Post not found")

        replies = await self.repository.get_replies(post_id)
        return post, list(replies)

    async def create(self, data: PostCreateRequest, author_id: int) -> Post:
        post = Post(content=data.content, author_id=author_id)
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

    async def get_list(self, list_params: PostListRequestParams) -> tuple[list[Post], int]:
        return await self.repository.get_list(offset=list_params.offset, limit=list_params.limit)

    async def like_post(self, post_id: int) -> Post | None:
        return await self.repository.increment_likes(post_id)

    async def reply_post(self, post_id: int, data: PostReplyRequest, reply_author_id: int) -> Post | None:
        post = await self.repository.get_by_id(post_id)
        if post is None:
            return None

        if post.parent_id is not None:
            raise HTTPException(status_code=400, detail="You can't reply to another reply")

        if reply_author_id == post.author_id:
            raise HTTPException(status_code=400, detail="You can't reply to your post")

        reply_post = Post(content=data.content, author_id=reply_author_id)
        reply_post.parent_id = post_id
        return await self.repository.save(reply_post)

    async def get_replies(self, post_id: int) -> list[Post]:
        return await self.repository.get_replies(post_id)


def get_post_service(repository: PostRepositoryDeps) -> PostService:
    return PostService(repository)


PostServiceDeps = Annotated[PostService, Depends(get_post_service)]
