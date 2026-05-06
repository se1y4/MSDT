-- Включаем расширение PostGIS для работы с геоданными
CREATE EXTENSION IF NOT EXISTS postgis;

-- Таблица сельскохозяйственных полей
CREATE TABLE IF NOT EXISTS fields (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    region      VARCHAR(100) NOT NULL DEFAULT 'Краснодарский край',
    area_ha     DOUBLE PRECISION,
    geometry    GEOMETRY(POLYGON, 4326),
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Таблица измерений влажности почвы (спутник / БПЛА)
CREATE TABLE IF NOT EXISTS soil_moisture_readings (
    id               SERIAL PRIMARY KEY,
    field_id         INTEGER REFERENCES fields(id) ON DELETE CASCADE,
    lat              DOUBLE PRECISION NOT NULL,
    lon              DOUBLE PRECISION NOT NULL,
    -- Индекс водного стресса растений (Normalized Difference Water Index)
    ndwi             DOUBLE PRECISION,
    -- Индекс влажности растительности (Normalized Difference Moisture Index)
    ndmi             DOUBLE PRECISION,
    moisture_percent DOUBLE PRECISION,
    source           VARCHAR(20) CHECK (source IN ('satellite', 'uav')) DEFAULT 'satellite',
    captured_at      TIMESTAMPTZ NOT NULL,
    created_at       TIMESTAMPTZ DEFAULT NOW()
);

-- Индексы для быстрых запросов
CREATE INDEX idx_readings_captured_at ON soil_moisture_readings(captured_at);
CREATE INDEX idx_readings_field_id    ON soil_moisture_readings(field_id);
CREATE INDEX idx_fields_geometry      ON fields USING GIST(geometry);

-- -------------------------------------------------------
-- Тестовые поля (Краснодарский и Ставропольский края)
-- -------------------------------------------------------
INSERT INTO fields (name, region, area_ha, geometry) VALUES
(
    'Поле Северное', 'Краснодарский край', 45.2,
    ST_GeomFromText('POLYGON((38.88 45.08, 38.92 45.08, 38.92 45.11, 38.88 45.11, 38.88 45.08))', 4326)
),
(
    'Поле Западное', 'Краснодарский край', 38.7,
    ST_GeomFromText('POLYGON((38.93 45.03, 38.97 45.03, 38.97 45.06, 38.93 45.06, 38.93 45.03))', 4326)
),
(
    'Поле Центральное', 'Краснодарский край', 62.1,
    ST_GeomFromText('POLYGON((38.98 45.00, 39.03 45.00, 39.03 45.04, 38.98 45.04, 38.98 45.00))', 4326)
),
(
    'Поле Восточное', 'Краснодарский край', 51.8,
    ST_GeomFromText('POLYGON((39.05 45.02, 39.09 45.02, 39.09 45.05, 39.05 45.05, 39.05 45.02))', 4326)
),
(
    'Поле Южное', 'Ставропольский край', 29.4,
    ST_GeomFromText('POLYGON((38.95 44.95, 38.99 44.95, 38.99 44.98, 38.95 44.98, 38.95 44.95))', 4326)
);

-- -------------------------------------------------------
-- Синтетические измерения: 10 снимков за последние 30 дней
-- для каждого поля (каждые 3 дня)
-- -------------------------------------------------------
INSERT INTO soil_moisture_readings
    (field_id, lat, lon, ndwi, ndmi, moisture_percent, source, captured_at)
SELECT
    f.id,
    -- Случайная точка внутри ограничивающего прямоугольника поля
    ST_YMin(f.geometry) + random() * (ST_YMax(f.geometry) - ST_YMin(f.geometry)),
    ST_XMin(f.geometry) + random() * (ST_XMax(f.geometry) - ST_XMin(f.geometry)),
    -- NDWI: от -0.4 до 0.4 (типичный диапазон для с/х полей)
    round((random() * 0.8 - 0.4)::numeric, 4),
    -- NDMI: от -0.2 до 0.5
    round((random() * 0.7 - 0.2)::numeric, 4),
    -- Влажность почвы в процентах: 15–65%
    round((15 + random() * 50)::numeric, 2),
    -- 70% снимков со спутника, 30% с БПЛА
    CASE WHEN random() > 0.3 THEN 'satellite' ELSE 'uav' END,
    -- Временной ряд с шагом 3 дня от текущего момента
    NOW() - (gs * INTERVAL '3 days')
FROM
    fields f,
    generate_series(0, 9) AS gs;
