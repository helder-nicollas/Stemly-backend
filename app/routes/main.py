from fastapi import APIRouter

from app.routes import auth_routes, music_routes, user_routes

router = APIRouter()

router.include_router(auth_routes.router)
router.include_router(user_routes.router)
router.include_router(music_routes.router)
