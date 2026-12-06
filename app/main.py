import sys
from pathlib import Path

# Ensure the root directory containing 'app' is in sys.path so that 'app.*'
# imports resolve regardless of whether uvicorn is launched from the project root
# (uvicorn app.main:app) or from inside the app directory (uvicorn main:app).
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import setup_logging, logger
from app.core.errors import register_error_handlers
from app.db.init_db import init_db
from app.api.routes import health, auth, transactions, analytics, budgets, goals, recurring, overview, assistant


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context for startup and shutdown routines."""
    setup_logging()
    logger.info("Initializing %s in %s mode...", settings.PROJECT_NAME, settings.APP_ENV)
    
    # Initialize database tables and default seed data
    try:
        init_db()
        logger.info("Database initialized successfully.")
    except Exception as e:
        logger.error("Failed to initialize database: %s", e)

    yield

    logger.info("Shutting down %s...", settings.PROJECT_NAME)


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Deterministic personal-finance backend with budget planning, goals, forecasting, and AI copilot",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Register standard error envelope handlers
register_error_handlers(app)

# CORS Middleware
# can be moved to a new file to optimize the app
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.BACKEND_CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Root health check endpoint
app.include_router(health.router)

# Versioned API routes under /api/v1
api_v1_prefix = settings.API_V1_STR
app.include_router(auth.router, prefix=api_v1_prefix)
app.include_router(transactions.router, prefix=api_v1_prefix)
app.include_router(budgets.router, prefix=api_v1_prefix)
app.include_router(goals.router, prefix=api_v1_prefix)
app.include_router(recurring.router, prefix=api_v1_prefix)
app.include_router(overview.router, prefix=api_v1_prefix)
app.include_router(analytics.router, prefix=api_v1_prefix)
app.include_router(assistant.router, prefix=api_v1_prefix)


@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "docs": "/docs",
        "health": "/health",
        "api_v1": api_v1_prefix,
    }
