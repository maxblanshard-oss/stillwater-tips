import { useState } from 'react'
import type { TacticRecommendation } from '../types'

interface Props { tactic: TacticRecommendation }

const confidenceColour = {
  High: 'bg-green-600',
  Medium: 'bg-amber-500',
  Low: 'bg-slate-500',
} as const

export function TacticCard({ tactic: t }: Props) {
  const [showWhy, setShowWhy] = useState(false)
  const [showEvidence, setShowEvidence] = useState(false)

  return (
    <div className="bg-slate-800 rounded-xl overflow-hidden">
      {/* Header */}
      <div className="flex items-start gap-3 p-4">
        <span className={`shrink-0 text-xs font-bold text-white px-2 py-1 rounded-full ${confidenceColour[t.confidence]}`}>
          #{t.rank}
        </span>
        <div className="flex-1 min-w-0">
          <div className="flex items-baseline justify-between gap-2">
            <h3 className="font-semibold text-white leading-tight">{t.title}</h3>
            <span className={`shrink-0 text-xs font-semibold ${t.confidence === 'High' ? 'text-green-400' : t.confidence === 'Medium' ? 'text-amber-400' : 'text-slate-400'}`}>
              {t.confidence}
            </span>
          </div>
        </div>
      </div>

      {/* What to do */}
      <div className="px-4 pb-3 text-sm text-slate-200 leading-relaxed">
        {t.what_to_do}
      </div>

      {/* Quick-reference chips */}
      <div className="px-4 pb-3 flex flex-wrap gap-2">
        {t.line && <Chip label="Line" value={t.line} />}
        {t.depth_range && <Chip label="Depth" value={t.depth_range} />}
        {t.retrieve && <Chip label="Retrieve" value={t.retrieve} />}
        {t.zone && <Chip label="Zone" value={t.zone} />}
      </div>

      {/* Flies */}
      {t.flies.length > 0 && (
        <div className="px-4 pb-3 text-xs text-slate-400">
          <span className="font-medium text-slate-300">Flies: </span>
          {t.flies.join(' · ')}
        </div>
      )}

      <div className="border-t border-slate-700 mx-4" />

      {/* Why toggle */}
      <button
        onClick={() => setShowWhy(v => !v)}
        className="w-full flex items-center justify-between px-4 py-3 text-sm font-medium text-slate-300 hover:text-white text-left"
      >
        <span>💡 Why this works</span>
        <span className="text-slate-500">{showWhy ? '▲' : '▼'}</span>
      </button>
      {showWhy && (
        <div className="px-4 pb-3 text-sm text-slate-300 leading-relaxed">
          {t.why_it_works}
        </div>
      )}

      {/* Evidence toggle */}
      {t.evidence_items.length > 0 && (
        <>
          <div className="border-t border-slate-700 mx-4" />
          <button
            onClick={() => setShowEvidence(v => !v)}
            className="w-full flex items-center justify-between px-4 py-3 text-sm font-medium text-slate-300 hover:text-white text-left"
          >
            <span>📄 Evidence ({t.evidence_items.length})</span>
            <span className="text-slate-500">{showEvidence ? '▲' : '▼'}</span>
          </button>
          {showEvidence && (
            <div className="px-4 pb-4 space-y-3">
              {t.evidence_items.map((item, i) => (
                <div key={i} className="border-l-2 border-slate-600 pl-3 space-y-1">
                  <p className="text-sm text-slate-200 italic">"{item.snippet}"</p>
                  <div className="flex items-center gap-2 text-xs text-slate-500">
                    <span>{item.source_title}</span>
                    {item.publication_date && <span>· {item.publication_date}</span>}
                    {item.source_url && (
                      <a
                        href={item.source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-water-500 hover:underline"
                      >
                        ↗
                      </a>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  )
}

function Chip({ label, value }: { label: string; value: string }) {
  return (
    <div className="bg-slate-700 rounded-lg px-2 py-1">
      <div className="text-xs text-slate-400">{label}</div>
      <div className="text-xs font-medium text-white">{value}</div>
    </div>
  )
}
