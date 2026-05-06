from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import SoilMoistureReading
from app.schemas import ReadingCreate, ReadingResponse

router = APIRouter()


@router.get("/", response_model=List[ReadingResponse], summary="Список измерений")
def list_readings(
    field_id: Optional[int] = Query(None, description="Фильтр по полю"),
    limit:    int            = Query(100, ge=1, le=1000),
    offset:   int            = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """Возвращает измерения влажности с поддержкой фильтрации и пагинации."""
    query = db.query(SoilMoistureReading)
    if field_id is not None:
        query = query.filter(SoilMoistureReading.field_id == field_id)
    return (
        query
        .order_by(SoilMoistureReading.captured_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


@router.get("/{reading_id}", response_model=ReadingResponse, summary="Получить измерение по ID")
def get_reading(reading_id: int, db: Session = Depends(get_db)):
    reading = db.query(SoilMoistureReading).filter(SoilMoistureReading.id == reading_id).first()
    if not reading:
        raise HTTPException(status_code=404, detail="Измерение не найдено")
    return reading


@router.post("/", response_model=ReadingResponse, status_code=201, summary="Добавить измерение")
def create_reading(data: ReadingCreate, db: Session = Depends(get_db)):
    """Добавляет новое измерение влажности почвы."""
    reading = SoilMoistureReading(**data.model_dump())
    db.add(reading)
    db.commit()
    db.refresh(reading)
    return reading


@router.delete("/{reading_id}", status_code=204, summary="Удалить измерение")
def delete_reading(reading_id: int, db: Session = Depends(get_db)):
    reading = db.query(SoilMoistureReading).filter(SoilMoistureReading.id == reading_id).first()
    if not reading:
        raise HTTPException(status_code=404, detail="Измерение не найдено")
    db.delete(reading)
    db.commit()
