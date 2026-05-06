from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Field
from app.schemas import FieldCreate, FieldResponse, FieldUpdate

router = APIRouter()


@router.get("/", response_model=List[FieldResponse], summary="Список всех полей")
def list_fields(db: Session = Depends(get_db)):
    """Возвращает все сельскохозяйственные поля."""
    return db.query(Field).all()


@router.get("/{field_id}", response_model=FieldResponse, summary="Получить поле по ID")
def get_field(field_id: int, db: Session = Depends(get_db)):
    field = db.query(Field).filter(Field.id == field_id).first()
    if not field:
        raise HTTPException(status_code=404, detail="Поле не найдено")
    return field


@router.post("/", response_model=FieldResponse, status_code=201, summary="Создать поле")
def create_field(data: FieldCreate, db: Session = Depends(get_db)):
    field = Field(**data.model_dump())
    db.add(field)
    db.commit()
    db.refresh(field)
    return field


@router.put("/{field_id}", response_model=FieldResponse, summary="Обновить поле")
def update_field(field_id: int, data: FieldUpdate, db: Session = Depends(get_db)):
    field = db.query(Field).filter(Field.id == field_id).first()
    if not field:
        raise HTTPException(status_code=404, detail="Поле не найдено")
    for key, value in data.model_dump(exclude_none=True).items():
        setattr(field, key, value)
    db.commit()
    db.refresh(field)
    return field


@router.delete("/{field_id}", status_code=204, summary="Удалить поле")
def delete_field(field_id: int, db: Session = Depends(get_db)):
    field = db.query(Field).filter(Field.id == field_id).first()
    if not field:
        raise HTTPException(status_code=404, detail="Поле не найдено")
    db.delete(field)
    db.commit()
