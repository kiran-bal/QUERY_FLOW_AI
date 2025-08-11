"use client"
import { useEffect, useState } from 'react'

import { useChat } from '@/context/ChatContext'
import Logo from './Logo'

interface SidebarProps {
  isOpen: boolean
  onToggle: () => void
}

export default function Sidebar({ isOpen, onToggle }: SidebarProps) {
  const { conversations, currentId, setCurrent, addConversation } = useChat()

  const handleNewChat = () => {
    const newId = addConversation()
    setCurrent(newId)
  }

  return (
    <div className={`fixed inset-y-0 left-0 w-72 sidebar transition-all duration-200 flex flex-col shadow-xl z-40 ${isOpen ? 'translate-x-0 opacity-100' : '-translate-x-full opacity-0'}`}>
      <div className="p-3 flex items-center justify-between border-b border-neutral-800">
        <div className="flex items-center gap-2">
          <Logo size="sm" />
        </div>
        <button onClick={onToggle} className="p-2 hover:bg-neutral-800 rounded" aria-label="Toggle Sidebar">
          ✕
        </button>
      </div>

      <div className="p-3 border-b border-neutral-800">
        <button
          onClick={handleNewChat}
          className="w-full px-3 py-2 rounded bg-blue-600 hover:bg-blue-500 text-white font-medium transition-colors"
        >
          + New Chat
        </button>
      </div>

      <div className="flex-1 overflow-y-auto">
        <div className="text-xs uppercase text-neutral-400 px-3 py-2">Recent</div>
        {conversations.length === 0 ? (
          <div className="px-3 py-2 text-neutral-400">No conversations yet</div>
        ) : (
          <div className="space-y-1">
            {conversations.map((conv) => (
              <button
                key={conv.id}
                onClick={() => setCurrent(conv.id)}
                className={`w-full text-left px-3 py-2 hover:bg-neutral-800 transition-colors ${
                  currentId === conv.id ? 'bg-neutral-800 text-white' : 'text-neutral-300'
                }`}
              >
                <div className="truncate">{conv.title || 'New Conversation'}</div>
                <div className="text-xs text-neutral-500 truncate">
                  {conv.messages.length > 0 ? conv.messages[conv.messages.length - 1].content.substring(0, 50) + '...' : 'No messages yet'}
                </div>
              </button>
            ))}
          </div>
        )}
      </div>

      <div className="border-t border-neutral-800 p-3">
        <a href="/inventories" className="flex items-center gap-2 hover:opacity-80 text-neutral-300">
          <span>📦</span>
          <span>Inventories</span>
        </a>
      </div>
    </div>
  )
}


