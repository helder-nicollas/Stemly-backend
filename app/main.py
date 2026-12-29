from fastapi import FastAPI

from app.errors.handlers.error_response import ErrorResponse
from app.errors.handlers.register_error_handlers import register_error_handlers
from app.routes.main import router

app = FastAPI(
    title="Stemly API",
    responses={"4XX": {"model": ErrorResponse}, "5XX": {"model": ErrorResponse}},
)

register_error_handlers(app)

app.include_router(router)
