"use client"
interface ToggleSwitchProps {
  ragOnly: boolean
  onChange: (value: boolean) => void
  compact?: boolean
}

export default function ToggleSwitch({ ragOnly, onChange, compact = false }: ToggleSwitchProps) {
  return (
    <div className={`flex items-center gap-2 ${compact ? 'text-xs' : 'text-sm'}`}>
      <span className="text-neutral-400">Mode:</span>
      <div className="flex bg-neutral-800 rounded-lg p-1">
        <button
          onClick={() => onChange(false)}
          className={`px-3 py-1.5 text-sm font-medium rounded-md transition-all ${
            !ragOnly
              ? 'bg-blue-600 text-white shadow-sm'
              : 'text-neutral-400 hover:text-neutral-200'
          }`}
        >
          Direct LLM
        </button>
        <button
          onClick={() => onChange(true)}
          className={`px-3 py-1.5 text-sm font-medium rounded-md transition-all ${
            ragOnly
              ? 'bg-blue-600 text-white shadow-sm'
              : 'text-neutral-400 hover:text-neutral-200'
          }`}
        >
          Knowledge Base
        </button>
      </div>
    </div>
  )
}


