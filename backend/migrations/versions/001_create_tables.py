"""Создание таблиц и начальные данные

Revision ID: 001
Revises:
Create Date: 2026-05-07
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
import geoalchemy2

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # PostGIS уже включён через init.sql, но на случай чистого запуска
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    op.create_table(
        "fields",
        sa.Column("id",         sa.Integer(),     primary_key=True),
        sa.Column("name",       sa.String(100),   nullable=False),
        sa.Column("region",     sa.String(100),   nullable=False, server_default="Краснодарский край"),
        sa.Column("area_ha",    sa.Float()),
        sa.Column("geometry",   geoalchemy2.types.Geometry("POLYGON", srid=4326)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("NOW()")),
    )

    op.create_table(
        "soil_moisture_readings",
        sa.Column("id",               sa.Integer(), primary_key=True),
        sa.Column("field_id",         sa.Integer(), sa.ForeignKey("fields.id", ondelete="CASCADE")),
        sa.Column("lat",              sa.Float(),   nullable=False),
        sa.Column("lon",              sa.Float(),   nullable=False),
        sa.Column("ndwi",             sa.Float()),
        sa.Column("ndmi",             sa.Float()),
        sa.Column("moisture_percent", sa.Float()),
        sa.Column("source",           sa.String(20),
                  sa.CheckConstraint("source IN ('satellite', 'uav')"),
                  server_default="satellite"),
        sa.Column("captured_at",      sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at",       sa.DateTime(timezone=True), server_default=sa.text("NOW()")),
    )

    # Вставляем тестовые поля (Краснодарский и Ставропольский края)
    op.execute("""
        INSERT INTO fields (name, region, area_ha, geometry) VALUES
        ('Поле Северное',    'Краснодарский край',  45.2,
            ST_GeomFromText('POLYGON((38.88 45.08, 38.92 45.08, 38.92 45.11, 38.88 45.11, 38.88 45.08))', 4326)),
        ('Поле Западное',    'Краснодарский край',  38.7,
            ST_GeomFromText('POLYGON((38.93 45.03, 38.97 45.03, 38.97 45.06, 38.93 45.06, 38.93 45.03))', 4326)),
        ('Поле Центральное', 'Краснодарский край',  62.1,
            ST_GeomFromText('POLYGON((38.98 45.00, 39.03 45.00, 39.03 45.04, 38.98 45.04, 38.98 45.00))', 4326)),
        ('Поле Восточное',   'Краснодарский край',  51.8,
            ST_GeomFromText('POLYGON((39.05 45.02, 39.09 45.02, 39.09 45.05, 39.05 45.05, 39.05 45.02))', 4326)),
        ('Поле Южное',       'Ставропольский край', 29.4,
            ST_GeomFromText('POLYGON((38.95 44.95, 38.99 44.95, 38.99 44.98, 38.95 44.98, 38.95 44.95))', 4326))
    """)

    # Генерируем синтетические измерения: 10 снимков за 30 дней для каждого поля
    op.execute("""
        INSERT INTO soil_moisture_readings
            (field_id, lat, lon, ndwi, ndmi, moisture_percent, source, captured_at)
        SELECT
            f.id,
            ST_YMin(f.geometry) + random() * (ST_YMax(f.geometry) - ST_YMin(f.geometry)),
            ST_XMin(f.geometry) + random() * (ST_XMax(f.geometry) - ST_XMin(f.geometry)),
            round((random() * 0.8 - 0.4)::numeric, 4),
            round((random() * 0.7 - 0.2)::numeric, 4),
            round((15 + random() * 50)::numeric, 2),
            CASE WHEN random() > 0.3 THEN 'satellite' ELSE 'uav' END,
            NOW() - (gs * INTERVAL '3 days')
        FROM fields f, generate_series(0, 9) AS gs
    """)


def downgrade() -> None:
    op.drop_table("soil_moisture_readings")
    op.drop_table("fields")
