import sys
import asyncio
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from contextlib import asynccontextmanager
import structlog
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from .core.config import settings
from .core.database import init_db
from .core.redis_client import get_redis, close_redis
try:
    from .core.elasticsearch_client import ensure_index, close_es
except ImportError:
    async def ensure_index(): pass
    async def close_es(): pass
from .api.routes import search, products, ai, website_ratings, product_intelligence

log = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("startup", app=settings.app_name, env=settings.app_env)
    try:
        await init_db()
        log.info("database_connected")
    except Exception as e:
        log.warning("database_unavailable", error=str(e))
    try:
        await get_redis()
        log.info("redis_connected")
    except Exception as e:
        log.warning("redis_unavailable", error=str(e))
    try:
        await ensure_index()
    except Exception as e:
        log.warning("elasticsearch_unavailable", error=str(e))
    yield
    try:
        await close_redis()
        await close_es()
    except Exception:
        pass
    log.info("shutdown")


app = FastAPI(
    title="USA Universal Search Agent API",
    description="AI-powered universal shopping intelligence platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    log.error("unhandled_exception", path=request.url.path, error=str(exc))
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


app.include_router(search.router, prefix="/api/v1")
app.include_router(products.router, prefix="/api/v1")
app.include_router(ai.router, prefix="/api/v1")
app.include_router(website_ratings.router, prefix="/api/v1")
app.include_router(product_intelligence.router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0", "app": settings.app_name}


@app.get("/")
async def root():
    return {"message": "USA Universal Search Agent API", "docs": "/docs"}
