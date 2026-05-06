<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue'
import { Chart, type ChartConfiguration, registerables } from 'chart.js'
import type { TimeSeriesPoint } from '../api/client'

Chart.register(...registerables)

const props = defineProps<{ data: TimeSeriesPoint[] }>()
const canvas = ref<HTMLCanvasElement>()
let chart: Chart | null = null

function buildChart() {
  if (!canvas.value) return
  chart?.destroy()

  const labels = props.data.map(p =>
    new Date(p.date).toLocaleDateString('ru-RU', { month: 'short', day: 'numeric' })
  )

  const cfg: ChartConfiguration = {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Влажность, %',
          data: props.data.map(p => p.avg_moisture),
          borderColor: '#795548',
          backgroundColor: 'rgba(121,85,72,0.08)',
          fill: true,
          yAxisID: 'yMoist',
          tension: 0.4,
          pointRadius: 3,
        },
        {
          label: 'NDWI',
          data: props.data.map(p => p.avg_ndwi),
          borderColor: '#1976D2',
          yAxisID: 'yIdx',
          tension: 0.4,
          pointRadius: 3,
        },
        {
          label: 'NDMI',
          data: props.data.map(p => p.avg_ndmi),
          borderColor: '#388E3C',
          yAxisID: 'yIdx',
          tension: 0.4,
          pointRadius: 3,
        },
      ],
    },
    options: {
      responsive: true,
      interaction: { mode: 'index', intersect: false },
      plugins: { legend: { position: 'bottom', labels: { boxWidth: 12 } } },
      scales: {
        yMoist: {
          type: 'linear',
          position: 'left',
          title: { display: true, text: 'Влажность, %' },
          min: 0, max: 100,
          grid: { color: 'rgba(0,0,0,0.05)' },
        },
        yIdx: {
          type: 'linear',
          position: 'right',
          title: { display: true, text: 'Индекс (-1…1)' },
          min: -1, max: 1,
          grid: { drawOnChartArea: false },
        },
      },
    },
  }
  chart = new Chart(canvas.value, cfg)
}

onMounted(buildChart)
watch(() => props.data, buildChart)
onUnmounted(() => chart?.destroy())
</script>

<template>
  <div class="chart-wrap">
    <p class="chart-title">Динамика влажности по датам</p>
    <canvas ref="canvas"></canvas>
  </div>
</template>

<style scoped>
.chart-wrap {
  margin-top: 16px;
  background: #fff;
  border-radius: 8px;
  padding: 12px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08);
}
.chart-title {
  font-size: 13px;
  font-weight: 600;
  color: #555;
  margin: 0 0 8px;
}
</style>
