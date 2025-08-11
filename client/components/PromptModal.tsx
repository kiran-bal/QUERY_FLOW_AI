"use client"
import { useEffect, useState } from 'react'

type Props = {
  open: boolean
  value: string
  onClose: () => void
  onSave: (val: string) => void
}

export default function PromptModal({ open, value, onClose, onSave }: Props) {
  const [currentValue, setCurrentValue] = useState(value)

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    if (open) window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open, onClose])

  // Update currentValue when value prop changes (when modal opens)
  useEffect(() => {
    setCurrentValue(value)
  }, [value])

  if (!open) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      <div className="absolute inset-0 bg-black/60" onClick={onClose} />
      <div className="relative w-[90vw] max-w-2xl rounded-xl border border-neutral-700 bg-neutral-900 text-neutral-100 floating-shadow p-4">
        <div className="flex items-center justify-between mb-2">
          <div className="text-lg font-medium">Agent Prompt</div>
          <button aria-label="Close" onClick={onClose} className="px-2 py-1 rounded hover:bg-neutral-800">✕</button>
        </div>
        <textarea
          value={currentValue}
          onChange={(e) => setCurrentValue(e.target.value)}
          className="w-full h-48 border border-neutral-700 bg-neutral-800 text-neutral-100 rounded-md p-3 focus:ring-2 focus:ring-blue-500 outline-none"
          placeholder="Guide the assistant's behavior..."
        />
        <div className="flex justify-end gap-2 mt-3">
          <button onClick={onClose} className="px-3 py-2 rounded border border-neutral-700 hover:bg-neutral-800">Cancel</button>
          <button onClick={() => { onSave(currentValue); onClose() }} className="px-4 py-2 rounded bg-blue-600 hover:bg-blue-500 text-white">Save</button>
        </div>
      </div>
    </div>
  )
}


