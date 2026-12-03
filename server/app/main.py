import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config import get_settings
from app.database import SessionLocal, engine
from app.migrations import ensure_donut_columns
from app.models import Base, User, UserRole
from app.routers import admin_donuts, auth, donuts, news, orders, uploads, users
from app.security import hash_password
from app.services.storage import ensure_storage_dirs, static_root

from fastapi.middleware.cors import CORSMiddleware

settings = get_settings()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("app")

is_production = settings.environment.upper() == "PRODUCTION"

ensure_storage_dirs()


def create_admin_if_configured() -> None:
    if not settings.admin_email or not settings.admin_password:
        return

    db = SessionLocal()
    try:
        admin_email = settings.admin_email.lower()

        existing_admin = db.scalar(select(User).where(User.email == admin_email))
        if existing_admin:
            return

        try:
            hashed_password = hash_password(settings.admin_password)
        except ValueError:
            logger.error("Admin password is too long")
            return

        admin = User(
            email=admin_email,
            name=settings.admin_name,
            hashed_password=hashed_password,
            role=UserRole.ADMIN,
        )

        db.add(admin)
        db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_donut_columns()
    create_admin_if_configured()
    ensure_storage_dirs()
    yield


app = FastAPI(
    title="Donut B2B API",
    version="1.1.0",
    lifespan=lifespan,
    docs_url=None if is_production else "/docs",
    redoc_url=None if is_production else "/redoc",
    openapi_url=None if is_production else "/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
)

@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)

    response.headers.setdefault("X-Content-Type-Options", "nosniff")

    static_prefix = f"{settings.static_url_prefix.rstrip('/')}/"
    if request.url.path.startswith(static_prefix):
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'none'; style-src 'none'; sandbox",
        )
        response.headers.setdefault("Cache-Control", "public, max-age=86400")

    return response


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code >= 500 and is_production:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": "Internal server error"},
        )

    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": str(exc.detail)},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = [
        {
            "loc": error.get("loc"),
            "msg": error.get("msg"),
            "type": error.get("type"),
        }
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Validation error", "errors": errors},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error")

    if is_production:
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "type": exc.__class__.__name__,
            "message": str(exc),
        },
    )


app.mount(
    settings.static_url_prefix,
    StaticFiles(directory=str(static_root())),
    name="static",
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(donuts.router, prefix="/api/v1")
app.include_router(admin_donuts.router, prefix="/api/v1")
app.include_router(uploads.router, prefix="/api/v1")
app.include_router(news.router, prefix="/api/v1")
app.include_router(orders.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")


@app.get("/", tags=["health"])
def health():
    return {"status": "ok"}