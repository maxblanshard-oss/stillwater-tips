import { useState } from 'react'
import type { Reservoir } from '../types'

interface Props {
  reservoirs: Reservoir[]
  selectedId: number | null
  onSelect: (id: number) => void
}

export function ReservoirPicker({ reservoirs, selectedId, onSelect }: Props) {
  const [search, setSearch] = useState('')

  const filtered = reservoirs.filter(r =>
    r.name.toLowerCase().includes(search.toLowerCase()) ||
    r.region.toLowerCase().includes(search.toLowerCase())
  )

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-xl font-bold text-white mb-1">Choose Reservoir</h2>
        <p className="text-sm text-slate-400">Select your water for today's tactics.</p>
      </div>

      <input
        type="search"
        placeholder="Search reservoirs…"
        value={search}
        onChange={e => setSearch(e.target.value)}
        className="w-full bg-slate-800 text-white placeholder-slate-500 rounded-xl px-4 py-3 text-sm outline-none focus:ring-2 focus:ring-water-500"
      />

      <div className="space-y-2">
        {filtered.map(r => (
          <button
            key={r.id}
            onClick={() => onSelect(r.id)}
            className={`w-full text-left rounded-xl px-4 py-3 transition-colors ${
              selectedId === r.id
                ? 'bg-water-600 text-white'
                : 'bg-slate-800 text-slate-200 hover:bg-slate-700'
            }`}
          >
            <div className="font-medium">{r.name}</div>
            <div className="text-xs text-slate-400 mt-0.5">{r.region}</div>
          </button>
        ))}
        {filtered.length === 0 && (
          <p className="text-slate-500 text-sm text-center py-8">No reservoirs found</p>
        )}
      </div>
    </div>
  )
}
