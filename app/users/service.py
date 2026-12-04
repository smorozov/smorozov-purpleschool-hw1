import logging
from typing import Annotated

from fastapi import Depends, HTTPException
from sqlalchemy.exc import IntegrityError

from app.users.jwt import create_access_token
from app.users.model import User
from app.users.repository import UserRepositoryDeps
from app.users.schema import UserRegisterRequest, UserLoginRequest
from app.users.security import hash_password, verify_password

logger = logging.getLogger(__name__)


def get_user_service(user_repo: UserRepositoryDeps) -> UserService:
    return UserService(user_repo)


class UserService:
    def __init__(self, user_repo: UserRepositoryDeps):
        self.user_repo = user_repo

    async def get(self, user_id: int) -> User:
        return await self.user_repo.get_by_id(user_id)

    async def create(self, data: UserRegisterRequest) -> str:
        user = await self.user_repo.get_by_email(data.email)
        if user:
            raise HTTPException(400, "User already exists")

        hashed = hash_password(data.password)
        user = User(email=data.email, name=data.name, hashed_password=hashed)
        try:
            saved_user = await self.user_repo.save(user)
            return create_access_token(saved_user.id)
        except IntegrityError:
            raise HTTPException(400, "User already exists")

    
    async def authenticate(self, data: UserLoginRequest) -> str | None:
        user = await self.user_repo.get_by_email(data.email)
        if user is None:
            return None
        if not verify_password(data.password, user.hashed_password):
            return None
        return create_access_token(user.id)


UserServiceDeps = Annotated[UserService, Depends(get_user_service)]
