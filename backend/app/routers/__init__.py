from fastapi import APIRouter

from app.routers import auth, media, notifications, posts, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(posts.router)
api_router.include_router(notifications.router)
api_router.include_router(media.router)
