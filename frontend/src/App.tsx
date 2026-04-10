import { useState } from 'react'
import { useAppState } from './hooks/useAppState'
import { ConditionsBadge } from './components/ConditionsBadge'
import { TacticCard } from './components/TacticCard'
import { ReservoirPicker } from './components/ReservoirPicker'

type Tab = 'today' | 'reservoir' | 'settings'

export default function App() {
  const [tab, setTab] = useState<Tab>('today')
  const app = useAppState()

  return (
    <div className="min-h-screen bg-slate-900 text-white flex flex-col max-w-lg mx-auto">
      {/* Content */}
      <main className="flex-1 overflow-y-auto pb-24 pt-safe">
        {tab === 'today' && <TodayTab app={app} onGoToReservoir={() => setTab('reservoir')} />}
        {tab === 'reservoir' && (
          <div className="p-4">
            <ReservoirPicker
              reservoirs={app.reservoirs}
              selectedId={app.selectedId}
              onSelect={(id) => {
                app.selectReservoir(id)
                setTab('today')
              }}
            />
          </div>
        )}
        {tab === 'settings' && <SettingsTab app={app} />}
      </main>

      {/* Bottom nav */}
      <nav className="fixed bottom-0 left-0 right-0 bg-slate-900 border-t border-slate-700 flex max-w-lg mx-auto pb-safe">
        {(['today', 'reservoir', 'settings'] as Tab[]).map(t => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`flex-1 flex flex-col items-center py-3 gap-0.5 text-xs font-medium transition-colors ${
              tab === t ? 'text-water-500' : 'text-slate-500'
            }`}
          >
            <span className="text-lg">{t === 'today' ? '🎣' : t === 'reservoir' ? '🗺️' : '⚙️'}</span>
            <span className="capitalize">{t === 'today' ? 'Today' : t === 'reservoir' ? 'Reservoir' : 'Settings'}</span>
          </button>
        ))}
      </nav>
    </div>
  )
}

function TodayTab({ app, onGoToReservoir }: { app: ReturnType<typeof useAppState>; onGoToReservoir: () => void }) {
  const { selectedReservoir, response, loadingState, error, refresh } = app

  if (!selectedReservoir) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] p-8 text-center space-y-4">
        <span className="text-5xl">🎣</span>
        <h2 className="text-xl font-bold">No reservoir selected</h2>
        <p className="text-slate-400 text-sm">Choose your water to get today's recommendations.</p>
        <button
          onClick={onGoToReservoir}
          className="bg-water-600 hover:bg-water-500 text-white font-semibold px-6 py-3 rounded-xl transition-colors"
        >
          Choose Reservoir
        </button>
      </div>
    )
  }

  return (
    <div className="p-4 space-y-4">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold">{selectedReservoir.name}</h1>
          <p className="text-slate-400 text-sm">{selectedReservoir.region}</p>
        </div>
        <button
          onClick={refresh}
          disabled={loadingState === 'fetching'}
          className="text-slate-400 hover:text-white disabled:opacity-40 p-2 transition-colors"
          aria-label="Refresh"
        >
          <span className={`text-xl inline-block ${loadingState === 'fetching' ? 'animate-spin' : ''}`}>↻</span>
        </button>
      </div>

      {/* Conditions */}
      {response && <ConditionsBadge conditions={response.conditions} />}

      {/* Loading */}
      {loadingState === 'fetching' && !response && (
        <div className="text-center py-12 text-slate-400">
          <div className="text-2xl animate-pulse mb-2">⏳</div>
          <p className="text-sm">Fetching conditions…</p>
        </div>
      )}

      {/* Error */}
      {loadingState === 'error' && (
        <div className="bg-red-900/40 border border-red-800 rounded-xl p-4 text-sm text-red-300">
          <p className="font-medium mb-1">Couldn't load recommendations</p>
          <p>{error}</p>
        </div>
      )}

      {/* Tactics */}
      {response && response.recommendations.length > 0 && (
        <div className="space-y-3">
          <h2 className="font-semibold text-slate-300 text-sm uppercase tracking-wide">
            Top Tactics
          </h2>
          {response.recommendations.map(t => (
            <TacticCard key={t.rank} tactic={t} />
          ))}
          <p className="text-xs text-slate-600 text-center pt-2">
            Updated {new Date(response.generated_at).toLocaleTimeString()}
          </p>
        </div>
      )}

      {/* Known banks */}
      {selectedReservoir.known_banks.length > 0 && (
        <div className="bg-slate-800 rounded-xl p-4">
          <p className="text-xs font-medium text-slate-400 uppercase tracking-wide mb-2">Known Areas</p>
          <div className="flex flex-wrap gap-2">
            {selectedReservoir.known_banks.map(b => (
              <span key={b} className="bg-slate-700 text-slate-300 text-xs px-2 py-1 rounded-lg">{b}</span>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function SettingsTab({ app }: { app: ReturnType<typeof useAppState> }) {
  const clearCache = () => {
    Object.keys(localStorage)
      .filter(k => k.startsWith('cached_'))
      .forEach(k => localStorage.removeItem(k))
    alert('Cache cleared')
  }

  return (
    <div className="p-4 space-y-6">
      <h2 className="text-xl font-bold">Settings</h2>

      <div className="bg-slate-800 rounded-xl overflow-hidden divide-y divide-slate-700">
        <div className="p-4">
          <p className="text-sm font-medium">Backend URL</p>
          <p className="text-xs text-slate-400 mt-1 font-mono">
            {import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}
          </p>
        </div>
        <div className="p-4">
          <p className="text-sm font-medium">Reservoirs loaded</p>
          <p className="text-xs text-slate-400 mt-1">{app.reservoirs.length} waters</p>
        </div>
      </div>

      <button
        onClick={clearCache}
        className="w-full bg-slate-800 hover:bg-slate-700 text-red-400 font-medium py-3 rounded-xl transition-colors text-sm"
      >
        Clear cached recommendations
      </button>

      <p className="text-xs text-slate-600 text-center">
        StillWater Tips · Personal use only · v0.1
      </p>
    </div>
  )
}
