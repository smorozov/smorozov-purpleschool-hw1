from typing import Annotated

from fastapi import Depends
from pydantic import BaseModel, Field, StringConstraints


class PostPath(BaseModel):
    post_id: int = Field(gt=0, description="Идентификатор публикации", examples=[1])


type PostPathDeps = Annotated[PostPath, Depends()]


Content = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=280),
    Field(
        description="Текст публикации.",
    ),
]


class PostCreateRequest(BaseModel):
    content: Content


class PostUpdateRequest(BaseModel):
    content: Content


class PostCreateResponse(BaseModel):
    id: int = Field(description="Идентификатор публикации", examples=[1])
    content: str

class PostGetResponse(BaseModel):
    id: int = Field(description="Идентификатор публикации", examples=[1])
    content: str
    likes_count: int
    replies: list[PostReplyResponse]

class PostUpdateResponse(BaseModel):
    id: int = Field(description="Идентификатор публикации", examples=[1])
    content: str | None = None

class PostListRequestParams(BaseModel):
    offset: int = Field(0, ge=0, description="Смещение начала списка", examples=[5])
    limit: int = Field(20, ge=1, le=100, description="Количество элементов списка", examples=[20])

class PostListItemResponse(BaseModel):
    id: int = Field(description="Идентификатор публикации", examples=[1])
    content: str
    likes_count: int

class PostListResponse(BaseModel):
    items: list[PostListItemResponse]
    total: int
    offset: int
    limit: int

class PostReplyRequest(BaseModel):
    content: Content

class PostReplyResponse(BaseModel):
    id: int
    content: str
