type Phase = {
  label: string
  startMs: number
  durationMs: number
}

type Props = {
  phases: Phase[]
}

export default function MetricsTimeline({ phases }: Props) {
  const total = Math.max(1, phases.reduce((acc, p) => Math.max(acc, p.startMs + p.durationMs), 0))
  return (
    <div className="w-full space-y-2">
      {phases.map((p, idx) => {
        const left = (p.startMs / total) * 100
        const width = (p.durationMs / total) * 100
        return (
          <div key={idx} className="text-sm">
            <div className="flex items-center justify-between">
              <div className="text-neutral-700">{p.label}</div>
              <div className="text-neutral-500">{p.durationMs.toFixed(0)} ms</div>
            </div>
            <div className="h-2 bg-neutral-200 rounded relative overflow-hidden">
              <div
                className="h-full bg-neutral-900 rounded absolute"
                style={{ left: `${left}%`, width: `${width}%` }}
              />
            </div>
          </div>
        )
      })}
    </div>
  )
}



