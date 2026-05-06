<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import L from 'leaflet'
import type { FeatureCollection, Feature } from 'geojson'

const props = defineProps<{
  geojson: FeatureCollection | null
  selectedId: number | null
}>()

const emit = defineEmits<{ (e: 'select', id: number): void }>()

const mapEl = ref<HTMLDivElement>()
let map: L.Map
let layer: L.GeoJSON

// Стиль полигона в зависимости от выделения
function style(feature: Feature | undefined): L.PathOptions {
  const selected = feature?.properties?.id === props.selectedId
  return {
    fillColor:   selected ? '#2E7D32' : '#81C784',
    fillOpacity: selected ? 0.7       : 0.35,
    color:       selected ? '#1B5E20' : '#388E3C',
    weight:      selected ? 3         : 1.5,
  }
}

onMounted(() => {
  map = L.map(mapEl.value!).setView([45.03, 38.97], 11)
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
  }).addTo(map)
})

// Перерисовываем слой при загрузке GeoJSON
watch(() => props.geojson, (gj) => {
  if (!gj || !map) return
  if (layer) layer.remove()
  layer = L.geoJSON(gj, {
    style,
    onEachFeature(feature, l) {
      if (!feature.properties) return
      const p = feature.properties
      l.bindTooltip(`<b>${p.name}</b><br>${p.region}<br>${p.area_ha} га`)
      l.on('click', () => emit('select', p.id as number))
    },
  }).addTo(map)
  if (layer.getBounds().isValid()) {
    map.fitBounds(layer.getBounds(), { padding: [24, 24] })
  }
})

// Обновляем подсветку при смене выбранного поля
watch(() => props.selectedId, () => {
  layer?.setStyle(style)
})
</script>

<template>
  <div ref="mapEl" class="map"></div>
</template>

<style scoped>
.map {
  flex: 1;
  height: 100%;
  min-height: 480px;
  border-radius: 12px;
  overflow: hidden;
}
</style>
