import os
from fastapi import FastAPI
from sqlalchemy import create_engine, text
from app.api.v1 import fields, readings

app = FastAPI(
    title="Мониторинг влажности почвы",
    description="API для анализа геопространственных данных влажности почвы (спутник / БПЛА)",
    version="2.0.0",
)

# Подключаем роутеры с версионированием /api/v1/
app.include_router(fields.router,   prefix="/api/v1/fields",   tags=["Поля"])
app.include_router(readings.router, prefix="/api/v1/readings", tags=["Измерения"])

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
