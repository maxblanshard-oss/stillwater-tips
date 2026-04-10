import { useState, useEffect, useCallback } from 'react'
import type { Reservoir, RecommendationResponse, LoadingState } from '../types'
import { api } from '../api/client'

const SELECTED_KEY = 'selected_reservoir_id'
const CACHE_KEY = (id: number) => `cached_response_${id}`
const CACHE_DATE_KEY = (id: number) => `cached_date_${id}`
const CACHE_TTL_MS = 2 * 60 * 60 * 1000 // 2 hours

function loadCached(id: number): RecommendationResponse | null {
  try {
    const raw = localStorage.getItem(CACHE_KEY(id))
    const dateStr = localStorage.getItem(CACHE_DATE_KEY(id))
    if (!raw || !dateStr) return null
    if (Date.now() - new Date(dateStr).getTime() > CACHE_TTL_MS) return null
    return JSON.parse(raw)
  } catch {
    return null
  }
}

function saveCache(response: RecommendationResponse) {
  localStorage.setItem(CACHE_KEY(response.reservoir.id), JSON.stringify(response))
  localStorage.setItem(CACHE_DATE_KEY(response.reservoir.id), new Date().toISOString())
}

export function useAppState() {
  const [reservoirs, setReservoirs] = useState<Reservoir[]>([])
  const [selectedId, setSelectedId] = useState<number | null>(() => {
    const saved = localStorage.getItem(SELECTED_KEY)
    return saved ? parseInt(saved, 10) : null
  })
  const [response, setResponse] = useState<RecommendationResponse | null>(null)
  const [loadingState, setLoadingState] = useState<LoadingState>('idle')
  const [error, setError] = useState<string | null>(null)

  // Load reservoir list once on mount
  useEffect(() => {
    api.fetchReservoirs().then(setReservoirs).catch(console.error)
  }, [])

  const fetchRecommendations = useCallback(async (id: number) => {
    setLoadingState('fetching')
    setError(null)

    // Show stale cache immediately while fetching
    const cached = loadCached(id)
    if (cached) setResponse(cached)

    try {
      const fresh = await api.fetchRecommendations(id)
      setResponse(fresh)
      saveCache(fresh)
      setLoadingState('loaded')
    } catch (e) {
      if (cached) {
        setLoadingState('loaded') // show stale data
      } else {
        setLoadingState('error')
        setError(e instanceof Error ? e.message : 'Failed to load')
      }
    }
  }, [])

  const selectReservoir = useCallback((id: number) => {
    setSelectedId(id)
    localStorage.setItem(SELECTED_KEY, String(id))
    fetchRecommendations(id)
  }, [fetchRecommendations])

  // Auto-load on mount if we have a saved selection
  useEffect(() => {
    if (selectedId !== null && response === null) {
      fetchRecommendations(selectedId)
    }
  }, [selectedId]) // eslint-disable-line

  const selectedReservoir = reservoirs.find(r => r.id === selectedId) ?? null

  return {
    reservoirs,
    selectedId,
    selectedReservoir,
    response,
    loadingState,
    error,
    selectReservoir,
    refresh: () => selectedId !== null && fetchRecommendations(selectedId),
  }
}
