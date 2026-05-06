import os
import time
import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text
from app.api.v1 import fields, readings, stats

logging.basicConfig(level=logging.INFO, format="%(levelname)-5s %(message)s")
logger = logging.getLogger("api")

app = FastAPI(
    title="Мониторинг влажности почвы",
    description="API для анализа геопространственных данных влажности почвы (спутник / БПЛА)",
    version="3.0.0",
)

# CORS — разрешаем запросы с фронтенда Vue
_origins = os.getenv("CORS_ORIGINS", "http://localhost,http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Логирование каждого запроса с временем выполнения
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    ms = round((time.time() - start) * 1000, 2)
    logger.info("%s %s → %s (%sms)", request.method, request.url.path, response.status_code, ms)
    return response


# Единый формат ошибок
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        {"error": "Ресурс не найден", "path": str(request.url.path)},
        status_code=404,
    )


@app.exception_handler(500)
async def server_error_handler(request: Request, exc):
    logger.error("Ошибка сервера: %s", exc)
    return JSONResponse({"error": "Внутренняя ошибка сервера"}, status_code=500)


# Роутеры с версионированием /api/v1/
app.include_router(fields.router,   prefix="/api/v1/fields",   tags=["Поля"])
app.include_router(readings.router, prefix="/api/v1/readings", tags=["Измерения"])
app.include_router(stats.router,    prefix="/api/v1/stats",    tags=["Статистика"])

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/soil_db")
engine = create_engine(DATABASE_URL)


@app.get("/health", tags=["Служебные"])
def health_check():
    """Проверка работоспособности сервиса."""
    return {"status": "ok", "service": "backend"}


@app.get("/db-check", tags=["Служебные"])
def db_check():
    """Проверка подключения к базе данных."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "connected", "database": "PostgreSQL/PostGIS"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}
