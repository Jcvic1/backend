from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from jose.exceptions import JOSEError
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from sqlalchemy.exc import SQLAlchemyError

from src.config.environment import settings
from src.middleware.error_handler import (
    ErrorHandler,
    jwt_exception_handler,
    sqlalchemy_exception_handler,
    validation_exception_handler,
)
from src.middleware.rate_limiter import limiter
from src.middleware.request_logger import log_requests
from src.routes import add_routers
from src.utils.logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("Application started successfully")
    yield
    logger.info("Application shutting down")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="FastAPI backend",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.middleware("http")(log_requests)
app.add_middleware(ErrorHandler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
app.add_exception_handler(JOSEError, jwt_exception_handler)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
add_routers(app)


@app.get("/health")
async def health_check() -> dict:
    return {"status": "healthy", "datetime": datetime.now()}


@app.get("/")
async def root() -> dict:
    return {"message": "Welcome to FastAPI Backend"}
