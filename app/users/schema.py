from pydantic import BaseModel, Field, field_validator


class UserRegisterRequest(BaseModel):
    name: str
    email: str
    password: str

    model_config = {"extra": "forbid"}

    @field_validator("password")
    @classmethod
    def validate_password_length(cls, value: str) -> str:
        if len(value.encode()) > 72:
            raise ValueError("Password too long")
        return value


class UserLoginRequest(BaseModel):
    email: str
    password: str

    model_config = {"extra": "forbid"}

class JWTResponse(BaseModel):
    token: str

class MeResponse(BaseModel):
    email: str
    name: str