import type { Reservoir, RecommendationResponse } from '../types'

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? ''

async function get<T>(path: string, params?: Record<string, string>): Promise<T> {
  const url = new URL(BASE_URL + path, window.location.origin)
  if (params) {
    Object.entries(params).forEach(([k, v]) => url.searchParams.set(k, v))
  }
  const res = await fetch(url.toString(), {
    headers: { 'Content-Type': 'application/json' },
  })
  if (!res.ok) throw new Error(`API error ${res.status}`)
  return res.json()
}

export const api = {
  fetchReservoirs: (): Promise<Reservoir[]> =>
    get('/api/v1/reservoirs'),

  fetchRecommendations: (reservoirId: number): Promise<RecommendationResponse> =>
    get('/api/v1/recommendations', { reservoir_id: String(reservoirId) }),
}
