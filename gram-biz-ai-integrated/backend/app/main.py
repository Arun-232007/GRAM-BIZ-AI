from contextlib import asynccontextmanager
import logging
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import config
from app.database import database
from app.models.response_models import HealthResponse
from app.routes.assessment import router as assessment_router
from app.routes.business import router as business_router
from app.routes.chatbot import router as chatbot_router
from app.routes.financial import router as financial_router
from app.routes.metadata import router as metadata_router
from app.routes.monthly_plan import router as monthly_plan_router
from app.services.ai_engine.location_lookup import get_dataset_counts

logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL, logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("grambiz")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    database.init_db()
    logger.info(
        "%s v%s started (env=%s, db=%s)",
        config.APP_NAME,
        config.APP_VERSION,
        config.ENV,
        config.DB_PATH,
    )
    yield


app = FastAPI(
    title=config.APP_NAME,
    version=config.APP_VERSION,
    description="Backend API for Gram-Biz AI rural micro-enterprise assessment and guidance.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_timing_and_logging(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - start) * 1000
    response.headers["X-Process-Time-Ms"] = f"{elapsed_ms:.2f}"
    logger.info(
        "%s %s -> %s (%.2fms)",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )
    return response


@app.exception_handler(ValueError)
async def value_error_handler(_request: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred."},
    )


app.include_router(assessment_router, prefix="/assessment", tags=["Assessment"])
app.include_router(chatbot_router, prefix="/chatbot", tags=["Chatbot"])
app.include_router(business_router, prefix="/business", tags=["Business"])
app.include_router(financial_router, prefix="/financial", tags=["Financial"])
app.include_router(monthly_plan_router, prefix="/monthly-plan", tags=["Monthly Plan"])
app.include_router(metadata_router, prefix="/metadata", tags=["Metadata"])


@app.get("/")
def root():
    return {
        "message": "API is running",
        "app_name": config.APP_NAME,
        "version": config.APP_VERSION,
    }


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check():
    return {
        "status": "ok",
        "app_name": config.APP_NAME,
        "version": config.APP_VERSION,
        "environment": config.ENV,
        "database": database.check_db_health(),
        "datasets": get_dataset_counts(),
    }
