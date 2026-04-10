export interface Reservoir {
  id: number
  name: string
  region: string
  lat: number
  lng: number
  area_hectares: number | null
  max_depth_m: number | null
  notes: string | null
  known_banks: string[]
}

export interface CurrentConditions {
  timestamp: string
  air_temp_c: number
  wind_speed_kph: number
  wind_direction_label: string
  cloud_cover_pct: number
  precipitation_mm: number
  pressure_hpa: number | null
  season: string
  light_level: string
  time_of_day: string
  wind_band: string
  temp_band: string
}

export interface EvidenceItem {
  snippet: string
  source_title: string
  source_url: string | null
  source_type: string
  publication_date: string | null
  trust_rating: number
}

export interface TacticRecommendation {
  rank: number
  title: string
  what_to_do: string
  why_it_works: string
  confidence: 'High' | 'Medium' | 'Low'
  confidence_score: number
  zone: string | null
  depth_range: string | null
  line: string | null
  flies: string[]
  retrieve: string | null
  evidence_items: EvidenceItem[]
}

export interface RecommendationResponse {
  reservoir: Reservoir
  conditions: CurrentConditions
  recommendations: TacticRecommendation[]
  cache_hit: boolean
  generated_at: string
}

export type LoadingState = 'idle' | 'fetching' | 'loaded' | 'error'
