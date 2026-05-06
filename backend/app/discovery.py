"""
Service Discovery на базе Redis.
Сервис регистрируется при старте и продлевает TTL через heartbeat-поток.
"""
import json
import logging
import os
import threading
import time
from datetime import datetime, timezone

import redis

logger = logging.getLogger("discovery")

REDIS_URL       = os.getenv("REDIS_URL", "redis://redis:6379/0")
SERVICE_ID      = os.getenv("SERVICE_ID", "backend-soil-monitoring")
SERVICE_ADDRESS = os.getenv("SERVICE_ADDRESS", "backend:8000")
SERVICE_TAGS    = ["api", "v1", "soil-monitoring", "geospatial", "fastapi"]
TTL             = 30  # секунд до истечения регистрации

_redis: redis.Redis = redis.from_url(REDIS_URL, decode_responses=True)


def _key(service_id: str) -> str:
    return f"service:{service_id}"


def register(service_id: str, address: str, tags: list[str]) -> None:
    """Регистрирует сервис в Redis с TTL."""
    payload = json.dumps({
        "id":            service_id,
        "address":       address,
        "tags":          tags,
        "registered_at": datetime.now(timezone.utc).isoformat(),
    })
    _redis.setex(_key(service_id), TTL, payload)
    logger.info("Сервис '%s' зарегистрирован по адресу %s", service_id, address)


def deregister(service_id: str) -> None:
    """Удаляет сервис из реестра."""
    _redis.delete(_key(service_id))
    logger.info("Сервис '%s' снят с регистрации", service_id)


def get_all(tag: str | None = None) -> list[dict]:
    """Возвращает все активные сервисы, опционально фильтруя по тегу."""
    services = []
    for key in _redis.keys("service:*"):
        raw = _redis.get(key)
        if raw:
            svc = json.loads(raw)
            if tag is None or tag in svc.get("tags", []):
                services.append(svc)
    return services


def _heartbeat() -> None:
    """Фоновый поток: продлевает TTL каждые TTL/2 секунд."""
    while True:
        time.sleep(TTL // 2)
        try:
            register(SERVICE_ID, SERVICE_ADDRESS, SERVICE_TAGS)
        except Exception as exc:
            logger.error("Ошибка heartbeat: %s", exc)


def start() -> None:
    """
    Вызывается при старте FastAPI.
    Регистрирует текущий сервис и запускает heartbeat-поток.
    """
    try:
        register(SERVICE_ID, SERVICE_ADDRESS, SERVICE_TAGS)
        thread = threading.Thread(target=_heartbeat, daemon=True, name="discovery-heartbeat")
        thread.start()
    except Exception as exc:
        # Не падаем при недоступном Redis — логируем и продолжаем
        logger.error("Не удалось подключиться к Redis: %s", exc)
