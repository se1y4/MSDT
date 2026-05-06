from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# ---------- Поля ----------

class FieldBase(BaseModel):
    name:    str           = Field(..., min_length=1, max_length=100)
    region:  str           = Field("Краснодарский край")
    area_ha: Optional[float] = Field(None, gt=0, description="Площадь в гектарах")


class FieldCreate(FieldBase):
    pass


class FieldUpdate(BaseModel):
    name:    Optional[str]   = Field(None, min_length=1, max_length=100)
    region:  Optional[str]   = None
    area_ha: Optional[float] = Field(None, gt=0)


class FieldResponse(FieldBase):
    id:         int
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ---------- Измерения ----------

class ReadingBase(BaseModel):
    field_id:         Optional[int]   = Field(None, description="ID поля")
    lat:              float            = Field(..., ge=-90,  le=90)
    lon:              float            = Field(..., ge=-180, le=180)
    ndwi:             Optional[float] = Field(None, ge=-1, le=1, description="Индекс NDWI")
    ndmi:             Optional[float] = Field(None, ge=-1, le=1, description="Индекс NDMI")
    moisture_percent: Optional[float] = Field(None, ge=0, le=100, description="Влажность, %")
    source:           str              = Field("satellite", pattern="^(satellite|uav)$")
    captured_at:      datetime         = Field(..., description="Время съёмки")


class ReadingCreate(ReadingBase):
    pass


class ReadingResponse(ReadingBase):
    id:         int
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ---------- Статистика (научные агрегаты) ----------

class FieldStatsResponse(BaseModel):
    field_id:       int
    avg_ndwi:       Optional[float] = Field(None, description="Среднее NDWI")
    avg_ndmi:       Optional[float] = Field(None, description="Среднее NDMI")
    avg_moisture:   Optional[float] = Field(None, description="Средняя влажность, %")
    readings_count: int              = Field(0,    description="Число измерений")
    latest_at:      Optional[datetime] = Field(None, description="Последнее измерение")


class TimeSeriesPoint(BaseModel):
    date:         datetime
    avg_ndwi:     Optional[float] = None
    avg_ndmi:     Optional[float] = None
    avg_moisture: Optional[float] = None
