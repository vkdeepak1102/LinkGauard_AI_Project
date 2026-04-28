import os
os.environ['OPENBLAS_MAIN_FREE'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'

from contextlib import asynccontextmanager
from dotenv import load_dotenv

load_dotenv()
from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.core.logger import setup_logger
from app.api.v1.endpoints import health, url, chatbot
from app.db.session import get_db, engine
from app.services.ml_service import get_ml_service

logger = setup_logger(__name__)

from app.db.base import Base
from app.models.url_scan import URLScan

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    logger.info("Loading ML models...")
    get_ml_service()
    
    settings.validate_setup()
    
    logger.info("Startup complete.")

    yield

    logger.info("Shutting down — disposing DB engine.")
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "success": False},
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled Exception: {request.method} {request.url} - {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred on the server.", "success": False},
    )

# CORS configuration
# If "*" is in origins, allow_credentials must be False
origins = [o.strip() for o in settings.ALLOWED_ORIGINS.split(",") if o.strip()]
has_wildcard = "*" in origins or not origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins else ["*"],
    allow_credentials=not has_wildcard,  # Must be False if using wildcard "*"
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root(db=Depends(get_db)):
    try:
        from sqlalchemy import text
        await db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
        
    return {
        "message": "LinkGuard AI Backend is running",
        "status": "online",
        "database": db_status,
        "docs": "/docs"
    }

app.include_router(health.router, prefix="/api/v1/healthcheck", tags=["healthcheck"])
app.include_router(url.router,    prefix="/api/v1/url",         tags=["url"])
app.include_router(chatbot.router, prefix="/api/v1/chatbot",   tags=["chatbot"])