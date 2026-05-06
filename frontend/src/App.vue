<script setup lang="ts">
import { ref, onMounted } from 'vue'
import type { FeatureCollection } from 'geojson'
import FieldMap from './components/FieldMap.vue'
import MoistureChart from './components/MoistureChart.vue'
import { api, type Field, type FieldStats, type TimeSeriesPoint, type Service } from './api/client'

const fields      = ref<Field[]>([])
const geojson     = ref<FeatureCollection | null>(null)
const selectedId  = ref<number | null>(null)
const stats       = ref<FieldStats | null>(null)
const timeseries  = ref<TimeSeriesPoint[]>([])
const loadingData   = ref(false)
const error         = ref<string | null>(null)
const services      = ref<Service[]>([])
const showServices  = ref(false)

onMounted(async () => {
  try {
    ;[fields.value, geojson.value, services.value] = await Promise.all([
      api.fields(), api.geojson(), api.services(),
    ])
  } catch {
    error.value = 'Не удалось загрузить данные с сервера'
  }
})

async function selectField(id: number) {
  selectedId.value = id
  loadingData.value = true
  error.value = null
  try {
    ;[stats.value, timeseries.value] = await Promise.all([
      api.stats(id),
      api.timeseries(id),
    ])
  } catch {
    error.value = 'Ошибка загрузки статистики поля'
  } finally {
    loadingData.value = false
  }
}

const selectedField = () => fields.value.find(f => f.id === selectedId.value)
</script>

<template>
  <div class="app">
    <!-- Шапка -->
    <header class="header">
      <span class="header-icon">🌱</span>
      <h1>Мониторинг влажности почвы</h1>
      <span class="header-sub">Геопространственный анализ · Спутник / БПЛА</span>
    </header>

    <div class="content">
      <!-- Боковая панель -->
      <aside class="sidebar">
        <label class="label">Выберите поле</label>
        <select class="select" :value="selectedId" @change="selectField(+($event.target as HTMLSelectElement).value)">
          <option value="" disabled selected>— список полей —</option>
          <option v-for="f in fields" :key="f.id" :value="f.id">
            {{ f.name }} ({{ f.area_ha }} га)
          </option>
        </select>

        <div v-if="loadingData" class="hint">Загрузка…</div>
        <div v-if="error" class="error">{{ error }}</div>

        <template v-if="stats && !loadingData">
          <p class="field-meta" v-if="selectedField()">
            📍 {{ selectedField()!.region }}
          </p>

          <!-- Карточки статистики -->
          <div class="stats-grid">
            <div class="stat-card moisture">
              <div class="stat-val">{{ stats.avg_moisture?.toFixed(1) }}%</div>
              <div class="stat-key">Влажность</div>
            </div>
            <div class="stat-card ndwi">
              <div class="stat-val">{{ stats.avg_ndwi?.toFixed(3) }}</div>
              <div class="stat-key">NDWI</div>
            </div>
            <div class="stat-card ndmi">
              <div class="stat-val">{{ stats.avg_ndmi?.toFixed(3) }}</div>
              <div class="stat-key">NDMI</div>
            </div>
            <div class="stat-card count">
              <div class="stat-val">{{ stats.readings_count }}</div>
              <div class="stat-key">Снимков</div>
            </div>
          </div>

          <!-- График временного ряда -->
          <MoistureChart v-if="timeseries.length" :data="timeseries" />
        </template>

        <div v-else-if="!selectedId" class="hint">
          Выберите поле или кликните на карте
        </div>

        <!-- Панель зарегистрированных сервисов (Service Discovery) -->
        <div class="services-section">
          <div class="services-header" @click="showServices = !showServices">
            <span class="label">Сервисы</span>
            <span class="services-count">{{ services.length }}</span>
            <span class="toggle">{{ showServices ? '▾' : '▸' }}</span>
          </div>
          <template v-if="showServices">
            <div v-if="!services.length" class="hint">Нет активных сервисов</div>
            <div v-for="s in services" :key="s.id" class="service-card">
              <div class="svc-id">{{ s.id }}</div>
              <div class="svc-addr">📡 {{ s.address }}</div>
              <div class="svc-tags">
                <span v-for="t in s.tags" :key="t" class="tag">{{ t }}</span>
              </div>
            </div>
          </template>
        </div>
      </aside>

      <!-- Карта -->
      <FieldMap
        :geojson="geojson"
        :selected-id="selectedId"
        @select="selectField"
      />
    </div>
  </div>
</template>

<style>
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  background: #F1F8E9;
  color: #333;
}

.app { display: flex; flex-direction: column; height: 100vh; }

.header {
  display: flex;
  align-items: center;
  gap: 10px;
  background: #2E7D32;
  color: #fff;
  padding: 12px 20px;
  flex-shrink: 0;
}
.header-icon { font-size: 22px; }
.header h1   { font-size: 18px; font-weight: 600; }
.header-sub  { font-size: 12px; opacity: 0.75; margin-left: auto; }

.content { display: flex; flex: 1; overflow: hidden; gap: 0; }

/* Боковая панель */
.sidebar {
  width: 300px;
  flex-shrink: 0;
  background: #f9fbe7;
  border-right: 1px solid #dcedc8;
  padding: 16px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.label  { font-size: 12px; font-weight: 600; color: #555; text-transform: uppercase; letter-spacing: .5px; }
.select { width: 100%; padding: 8px 10px; border: 1px solid #c5e1a5; border-radius: 6px; background: #fff; font-size: 14px; cursor: pointer; }
.select:focus { outline: none; border-color: #2E7D32; }

.field-meta { font-size: 13px; color: #666; }

.hint  { font-size: 13px; color: #888; text-align: center; padding: 12px 0; }
.error { font-size: 13px; color: #c62828; background: #ffebee; padding: 8px; border-radius: 6px; }

/* Карточки статистики */
.stats-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}
.stat-card {
  background: #fff;
  border-radius: 8px;
  padding: 10px;
  text-align: center;
  box-shadow: 0 1px 3px rgba(0,0,0,0.07);
  border-top: 3px solid #ccc;
}
.stat-card.moisture { border-color: #795548; }
.stat-card.ndwi     { border-color: #1976D2; }
.stat-card.ndmi     { border-color: #388E3C; }
.stat-card.count    { border-color: #FFA000; }

.stat-val { font-size: 22px; font-weight: 700; color: #222; }
.stat-key { font-size: 11px; color: #888; margin-top: 2px; text-transform: uppercase; }

/* Сервисы */
.services-section { border-top: 1px solid #dcedc8; padding-top: 10px; }
.services-header {
  display: flex; align-items: center; gap: 6px;
  cursor: pointer; user-select: none;
}
.services-header:hover .label { color: #2E7D32; }
.services-count {
  background: #c8e6c9; color: #1B5E20;
  font-size: 11px; font-weight: 700;
  border-radius: 10px; padding: 1px 6px;
}
.toggle { margin-left: auto; color: #888; }
.service-card {
  background: #fff; border-radius: 6px;
  padding: 8px 10px; margin-top: 6px;
  font-size: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.06);
  border-left: 3px solid #66BB6A;
}
.svc-id   { font-weight: 600; color: #222; margin-bottom: 2px; }
.svc-addr { color: #666; margin-bottom: 4px; }
.svc-tags { display: flex; flex-wrap: wrap; gap: 4px; }
.tag {
  background: #e8f5e9; color: #2E7D32;
  border-radius: 4px; padding: 1px 6px; font-size: 10px;
}
</style>
