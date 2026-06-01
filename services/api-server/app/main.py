"""DevOps AI Platform - Inference API Server"""
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from contextlib import asynccontextmanager
import logging, time, os
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response
import mlflow

from app.routers import predict, health, models
from app.middleware.auth import verify_api_key
from app.middleware.rate_limit import RateLimitMiddleware

REQUEST_COUNT = Counter('api_requests_total', 'Total API requests', ['method', 'endpoint', 'status'])
REQUEST_LATENCY = Histogram('api_request_duration_seconds', 'Request latency', ['endpoint'])
MODEL_PREDICTIONS = Counter('model_predictions_total', 'Total model predictions', ['model_name', 'version'])

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting DevOps AI Platform API...")
    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000"))
    app.state.model_cache = {}
    logger.info("API Server ready")
    yield
    app.state.model_cache.clear()

app = FastAPI(
    title="DevOps AI Platform API",
    description="Production ML Inference API with full observability",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
)

app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "").split(","),
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.add_middleware(RateLimitMiddleware, requests_per_minute=100)

app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(predict.router, prefix="/api/v1/predict", tags=["inference"],
    dependencies=[Depends(verify_api_key)])
app.include_router(models.router, prefix="/api/v1/models", tags=["models"],
    dependencies=[Depends(verify_api_key)])

@app.middleware("http")
async def track_metrics(request, call_next):
    start = time.time()
    response = await call_next(request)
    REQUEST_COUNT.labels(method=request.method, endpoint=request.url.path, status=response.status_code).inc()
    REQUEST_LATENCY.labels(endpoint=request.url.path).observe(time.time() - start)
    return response

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
