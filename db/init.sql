-- Включаем расширение PostGIS до запуска Alembic-миграций.
-- Таблицы создаются через миграции (см. backend/migrations/).
CREATE EXTENSION IF NOT EXISTS postgis;
