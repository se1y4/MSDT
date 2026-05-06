import axios from 'axios'
import type { FeatureCollection } from 'geojson'

const http = axios.create({ baseURL: '/api/v1' })

export interface Field {
  id: number
  name: string
  region: string
  area_ha: number | null
  created_at: string
}

export interface FieldStats {
  field_id: number
  avg_ndwi: number | null
  avg_ndmi: number | null
  avg_moisture: number | null
  readings_count: number
  latest_at: string | null
}

export interface TimeSeriesPoint {
  date: string
  avg_ndwi: number | null
  avg_ndmi: number | null
  avg_moisture: number | null
}

export interface Service {
  id:            string
  address:       string
  tags:          string[]
  registered_at: string
}

export const api = {
  fields:     () => http.get<Field[]>('/fields/').then(r => r.data),
  geojson:    () => http.get<FeatureCollection>('/fields/geojson').then(r => r.data),
  stats:      (id: number) => http.get<FieldStats>(`/stats/fields/${id}`).then(r => r.data),
  timeseries: (id: number) => http.get<TimeSeriesPoint[]>(`/stats/timeseries?field_id=${id}`).then(r => r.data),
  services:   (tag?: string) => http.get<Service[]>(`/discovery/services${tag ? `?tag=${tag}` : ''}`).then(r => r.data),
}
