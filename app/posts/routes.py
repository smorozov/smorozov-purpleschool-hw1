import logging
from collections import defaultdict
import time
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException

from app.posts.schema import (
    PostCreateRequest,
    PostCreateResponse,
    PostGetResponse,
    PostPath,
    PostUpdateRequest,
    PostUpdateResponse,
    PostPathDeps, PostListRequestParams, PostListResponse, PostReplyRequest, PostReplyResponse, PostListItemResponse,
)
from app.posts.service import PostServiceDeps
from app.users.current_user import CurrentUserDeps

router = APIRouter(prefix="/v1/posts", tags=["Posts"])
logger = logging.getLogger(__name__)

NOT_FOUND_RESPONSES: dict[int | str, dict[str, Any]] = {
    404: {"description": "Публикация не найдена"}
}

DEBOUNCE: float = 10.0
user_requests: dict[int, float] = defaultdict(float)

@router.get(
    "/{post_id}",
    response_model=PostGetResponse,
    responses=NOT_FOUND_RESPONSES,
    summary="Получает публикацию по ID",
    description="Получает детали публикации по ID. Если публикация не найдена, возвращает ошибку.",
)
async def get_post(service: PostServiceDeps, path: PostPathDeps):
    logger.info("Запрос публикации по ID: %s", extra={"post_id": path.post_id})
    post, replies = await service.get_post_by_id(path.post_id)

    return PostGetResponse(
        id=post.id,
        content=post.content,
        likes_count=post.likes_count,
        replies=[
            PostReplyResponse(
                id=r.id,
                content=r.content
            )
            for r in replies
        ])

@router.post(
    "/",
    response_model=PostCreateResponse,
    status_code=201,
    summary="Создаёт публикацию",
    description="Сохраняет запись в БД с деталями публикации.",
)
async def create_post(service: PostServiceDeps, data: PostCreateRequest, current_user: CurrentUserDeps):
    await check_debounce(current_user.id, time.time())
    post = await service.create(data, current_user.id)
    user_requests[current_user.id] = time.time()
    return PostCreateResponse(id=post.id, content=post.content)

async def check_debounce(user_id: int, current_time: float):
    if current_time - user_requests[user_id] < DEBOUNCE:
        raise HTTPException(429, "Too many requests")

@router.patch(
    "/{post_id}",
    response_model=PostUpdateResponse,
    responses=NOT_FOUND_RESPONSES,
    summary="Обновляет публикацию",
    description="Обновляет содержание публикации и сохраняет в БД. Если публикация не найдена, возвращает ошибку.",
)
async def update_post(service: PostServiceDeps, data: PostUpdateRequest, path: Annotated[PostPath, Depends(PostPath)]):
    post = await service.update(path.post_id, data)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    return PostUpdateResponse(id=post.id, content=post.content)


@router.delete(
    "/{post_id}",
    status_code=204,
    responses=NOT_FOUND_RESPONSES,
    summary="Удаляет публикацию",
    description="Находит и удаляет из БД запись публикации по ID. Если публикация не найдена, возвращает ошибку.",
)
async def delete_post(service: PostServiceDeps, path: Annotated[PostPath, Depends(PostPath)]):
    success = await service.soft_delete(path.post_id)
    if not success:
        raise HTTPException(status_code=404, detail="Post not found")

@router.get(
    "/",
    response_model=PostListResponse,
    summary="Список публикаций",
    description="Возвращает публикации, упорядоченные по дате с limit и offset"
)
async def get_post_list(service: PostServiceDeps, params: PostListRequestParams = Depends()):
    posts, total = await service.get_list(params)
    return PostListResponse(
        items=[
            PostListItemResponse(
                id=p.id,
                content=p.content,
                likes_count=p.likes_count
            )
            for p in posts
        ],
        total=total,
        offset=params.offset,
        limit=params.limit
    )

@router.post(
    "/{post_id}/like",
    response_model=PostListItemResponse,
    responses=NOT_FOUND_RESPONSES,
    summary="Увеличивает число like",
    description="Увеличивает число like на 1 для публикации с указанным id"
)
async def like(service: PostServiceDeps, path: Annotated[PostPath, Depends(PostPath)]):
    post = await service.like_post(path.post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return PostListItemResponse(id=post.id, content=post.content, likes_count=post.likes_count)

@router.post(
    "/{post_id}/reply",
    response_model=PostReplyResponse,
    responses=NOT_FOUND_RESPONSES,
    summary="Отзыв на публикацию",
    description="Добавляет отзыв на публикацию"
)
async def reply(service: PostServiceDeps, data: PostReplyRequest, path: Annotated[PostPath,Depends(PostPath)],
                current_user: CurrentUserDeps):
    await check_debounce(current_user.id, time.time())
    reply_post = await service.reply_post(path.post_id, data, current_user.id)
    if reply_post is None:
        raise HTTPException(status_code=404, detail="Parent post not found")

    user_requests[current_user.id] = time.time()
    return PostReplyResponse(id=reply_post.id, content=reply_post.content)