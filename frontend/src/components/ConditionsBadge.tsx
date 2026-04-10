import type { CurrentConditions } from '../types'

interface Props { conditions: CurrentConditions }

export function ConditionsBadge({ conditions: c }: Props) {
  return (
    <div className="bg-slate-800 rounded-xl p-4 space-y-2">
      <div className="flex flex-wrap gap-3 text-sm font-medium">
        <span className="flex items-center gap-1">
          🌡️ {c.air_temp_c}°C
        </span>
        <span className="flex items-center gap-1">
          💨 {c.wind_direction_label} {c.wind_speed_kph}kph
        </span>
        <span className="flex items-center gap-1">
          ☁️ {c.cloud_cover_pct}%
        </span>
        {c.pressure_hpa && (
          <span className="flex items-center gap-1">
            🔵 {c.pressure_hpa}hPa
          </span>
        )}
      </div>
      <div className="text-xs text-slate-400 capitalize">
        {c.season} · {c.time_of_day} · {c.light_level} · {c.wind_band} wind
      </div>
    </div>
  )
}
