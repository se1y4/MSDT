from typing import Optional
from fastapi import APIRouter, Query
from pydantic import BaseModel
import app.discovery as disc

router = APIRouter()


class RegisterRequest(BaseModel):
    id:      str
    address: str
    tags:    list[str] = []


@router.get("/services", summary="Список активных сервисов")
def list_services(tag: Optional[str] = Query(None, description="Фильтр по тегу")):
    """
    Возвращает все сервисы, зарегистрированные в Redis.
    Сервис считается живым, пока не истёк его TTL (heartbeat продлевает его).
    """
    return disc.get_all(tag)


@router.post("/register", status_code=201, summary="Зарегистрировать сервис")
def register_service(data: RegisterRequest):
    """Регистрирует внешний сервис (например, генератор данных из ЛР 6)."""
    disc.register(data.id, data.address, data.tags)
    return {"status": "registered", "id": data.id}


@router.delete("/services/{service_id}", status_code=204, summary="Снять сервис с регистрации")
def deregister_service(service_id: str):
    disc.deregister(service_id)
