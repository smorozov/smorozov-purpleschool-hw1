import logging

from fastapi import APIRouter, HTTPException

from app.users.schema import JWTResponse, UserLoginRequest, UserRegisterRequest
from app.users.service import UserServiceDeps

router = APIRouter(prefix="/v1/auth", tags=["Auth"])
logger = logging.getLogger(__name__)

@router.post("/register", response_model=JWTResponse, status_code=201)
async def create_task(service: UserServiceDeps, data: UserRegisterRequest):
    token = await service.create(data)
    return JWTResponse(
        token=token
    )

@router.post("/login", response_model=JWTResponse)
async def create_task(service: UserServiceDeps, data: UserLoginRequest):
    token = await service.authenticate(data)
    if token is None:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    return JWTResponse(
        token=token
    )