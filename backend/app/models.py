from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, CheckConstraint, text
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from app.database import Base


class Field(Base):
    """Сельскохозяйственное поле."""
    __tablename__ = "fields"

    id         = Column(Integer, primary_key=True)
    name       = Column(String(100), nullable=False)
    region     = Column(String(100), nullable=False, server_default="Краснодарский край")
    area_ha    = Column(Float)
    geometry   = Column(Geometry("POLYGON", srid=4326))
    created_at = Column(DateTime(timezone=True), server_default=text("NOW()"))

    readings = relationship("SoilMoistureReading", back_populates="field", cascade="all, delete")


class SoilMoistureReading(Base):
    """Измерение влажности почвы (спутник или БПЛА)."""
    __tablename__ = "soil_moisture_readings"

    id               = Column(Integer, primary_key=True)
    field_id         = Column(Integer, ForeignKey("fields.id", ondelete="CASCADE"))
    lat              = Column(Float, nullable=False)
    lon              = Column(Float, nullable=False)
    ndwi             = Column(Float)   # Normalized Difference Water Index
    ndmi             = Column(Float)   # Normalized Difference Moisture Index
    moisture_percent = Column(Float)
    source           = Column(
        String(20),
        CheckConstraint("source IN ('satellite', 'uav')"),
        server_default="satellite",
    )
    captured_at = Column(DateTime(timezone=True), nullable=False)
    created_at  = Column(DateTime(timezone=True), server_default=text("NOW()"))

    field = relationship("Field", back_populates="readings")
