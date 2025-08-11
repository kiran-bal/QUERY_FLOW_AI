"use client"
import { createContext, useContext, useMemo, useState, useEffect } from 'react'

type Message = { role: 'user' | 'assistant' | 'system', content: string }
type Conversation = { id: string, title: string, messages: Message[] }

type ChatContextType = {
  conversations: Conversation[]
  currentId: string | null
  ragOnly: boolean
  agentPrompt: string
  setRagOnly: (v: boolean) => void
  setAgentPrompt: (v: string) => void
  setCurrent: (id: string | null) => void
  addConversation: () => string
  pushMessage: (id: string, msg: Message) => void
  replaceLastAssistant: (id: string, content: string) => void
}

const ChatContext = createContext<ChatContextType | null>(null)

export function ChatProvider({ children }: { children: React.ReactNode }) {
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [currentId, setCurrentId] = useState<string | null>(null)
  const [ragOnly, setRagOnly] = useState(false)
  const [agentPrompt, setAgentPrompt] = useState("")

  // Load agent prompt from localStorage on mount
  useEffect(() => {
    const savedPrompt = localStorage.getItem('queryflow_agent_prompt')
    if (savedPrompt) {
      setAgentPrompt(savedPrompt)
    }
  }, [])

  // Save agent prompt to localStorage whenever it changes
  const handleSetAgentPrompt = (prompt: string) => {
    setAgentPrompt(prompt)
    localStorage.setItem('queryflow_agent_prompt', prompt)
  }

  const addConversation = () => {
    const id = Math.random().toString(36).slice(2)
    const conv: Conversation = { id, title: 'New chat', messages: [] }
    setConversations(prev => [conv, ...prev])
    setCurrentId(id)
    return id
  }

  const pushMessage = (id: string, msg: Message) => {
    setConversations(prev => prev.map(c => c.id === id ? { ...c, messages: [...c.messages, msg] } : c))
  }

  const replaceLastAssistant = (id: string, content: string) => {
    setConversations(prev => prev.map(c => {
      if (c.id !== id) return c
      const msgs = c.messages.slice()
      if (msgs.length && msgs[msgs.length - 1].role === 'assistant') {
        msgs[msgs.length - 1] = { role: 'assistant', content }
      }
      return { ...c, messages: msgs }
    }))
  }

  const value = useMemo(() => ({
    conversations,
    currentId,
    ragOnly,
    agentPrompt,
    setRagOnly,
    setAgentPrompt: handleSetAgentPrompt,
    setCurrent: setCurrentId,
    addConversation,
    pushMessage,
    replaceLastAssistant,
  }), [conversations, currentId, ragOnly, agentPrompt])

  return <ChatContext.Provider value={value}>{children}</ChatContext.Provider>
}

export function useChat() {
  const ctx = useContext(ChatContext)
  if (!ctx) throw new Error('useChat must be used within ChatProvider')
  return ctx
}



