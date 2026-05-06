"""Добавление индексов для оптимизации запросов

Revision ID: 002
Revises: 001
Create Date: 2026-05-07
"""
from typing import Sequence, Union
from alembic import op

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Индекс для временных рядов (выборка по дате)
    op.create_index("idx_readings_captured_at", "soil_moisture_readings", ["captured_at"])
    # Индекс для связи измерений с полем
    op.create_index("idx_readings_field_id", "soil_moisture_readings", ["field_id"])
    # GIST-индекс для геозапросов (GeoAlchemy2 создаёт его автоматически,
    # IF NOT EXISTS защищает от дублирования)
    op.execute("CREATE INDEX IF NOT EXISTS idx_fields_geometry ON fields USING GIST(geometry)")


def downgrade() -> None:
    op.drop_index("idx_readings_captured_at", "soil_moisture_readings")
    op.drop_index("idx_readings_field_id",    "soil_moisture_readings")
    op.execute("DROP INDEX IF EXISTS idx_fields_geometry")
