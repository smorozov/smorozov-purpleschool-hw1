from fastapi import FastAPI

from app.posts import routes as posts_routes
from app.users import routes as users_routes

app = FastAPI(
    title="Posts API",
    description="API для работы c публикациями",
    version="0.0.1",
    openapi_tags=[{"name": "Posts", "description": "Работа с публикациями"},
                  {"name": "Auth", "description": "Регистрация и аутентификация пользователей"}],
)

app.include_router(posts_routes.router)
app.include_router(users_routes.router)

