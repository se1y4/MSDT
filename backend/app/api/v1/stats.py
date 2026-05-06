from typing import List
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, Numeric
from app.database import get_db
from app.models import SoilMoistureReading
from app.schemas import FieldStatsResponse, TimeSeriesPoint

router = APIRouter()


@router.get(
    "/fields/{field_id}",
    response_model=FieldStatsResponse,
    summary="Агрегированная статистика по полю",
)
def field_stats(field_id: int, db: Session = Depends(get_db)):
    """
    Возвращает средние значения NDWI, NDMI и влажности почвы
    по всем измерениям для выбранного поля.
    """
    row = (
        db.query(
            func.round(func.avg(SoilMoistureReading.ndwi).cast(Numeric), 4).label("avg_ndwi"),
            func.round(func.avg(SoilMoistureReading.ndmi).cast(Numeric), 4).label("avg_ndmi"),
            func.round(func.avg(SoilMoistureReading.moisture_percent).cast(Numeric), 2).label("avg_moisture"),
            func.count(SoilMoistureReading.id).label("readings_count"),
            func.max(SoilMoistureReading.captured_at).label("latest_at"),
        )
        .filter(SoilMoistureReading.field_id == field_id)
        .first()
    )
    if row is None or row.readings_count == 0:
        raise HTTPException(status_code=404, detail="Измерений для данного поля не найдено")

    return {
        "field_id":      field_id,
        "avg_ndwi":      float(row.avg_ndwi)   if row.avg_ndwi   else None,
        "avg_ndmi":      float(row.avg_ndmi)   if row.avg_ndmi   else None,
        "avg_moisture":  float(row.avg_moisture) if row.avg_moisture else None,
        "readings_count": row.readings_count,
        "latest_at":     row.latest_at,
    }


@router.get(
    "/timeseries",
    response_model=List[TimeSeriesPoint],
    summary="Временной ряд влажности почвы",
)
def timeseries(
    field_id: int = Query(..., description="ID поля"),
    db: Session = Depends(get_db),
):
    """
    Возвращает суточные средние значения NDWI, NDMI и влажности
    для построения временных рядов на дашборде.
    """
    day = func.date_trunc("day", SoilMoistureReading.captured_at)

    rows = (
        db.query(
            day.label("date"),
            func.round(func.avg(SoilMoistureReading.ndwi).cast(Numeric), 4).label("avg_ndwi"),
            func.round(func.avg(SoilMoistureReading.ndmi).cast(Numeric), 4).label("avg_ndmi"),
            func.round(func.avg(SoilMoistureReading.moisture_percent).cast(Numeric), 2).label("avg_moisture"),
        )
        .filter(SoilMoistureReading.field_id == field_id)
        .group_by(day)
        .order_by(day)
        .all()
    )

    return [
        {
            "date":         row.date,
            "avg_ndwi":     float(row.avg_ndwi)    if row.avg_ndwi    else None,
            "avg_ndmi":     float(row.avg_ndmi)    if row.avg_ndmi    else None,
            "avg_moisture": float(row.avg_moisture) if row.avg_moisture else None,
        }
        for row in rows
    ]
