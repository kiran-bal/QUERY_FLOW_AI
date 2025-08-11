"use client"
import { useEffect, useRef, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import MetricsTimeline from './MetricsTimeline'
import Sidebar from './Sidebar'
import ToggleSwitch from './ToggleSwitch'
import PromptModal from './PromptModal'
import { useChat } from '@/context/ChatContext'
import { useAuth } from '@/context/AuthContext'
import Logo from './Logo'

type Message = { role: 'user' | 'assistant' | 'system', content: string }

export default function Chat() {
  const { conversations, currentId, setCurrent, addConversation, pushMessage, replaceLastAssistant, ragOnly, setRagOnly, agentPrompt, setAgentPrompt } = useChat()
  const { username, logout } = useAuth()
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [input, setInput] = useState('')
  const [isLocal, setIsLocal] = useState(true) // Default to local
  const [model, setModel] = useState('')
  const [loading, setLoading] = useState(false)
  const [metrics, setMetrics] = useState<any>({})
  const [promptOpen, setPromptOpen] = useState(false)
  const [ollamaAvailable, setOllamaAvailable] = useState<boolean | null>(null)
  const [availableModels, setAvailableModels] = useState<any[]>([])
  const [showScrollbar, setShowScrollbar] = useState(false)
  const abortRef = useRef<AbortController | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || loading) return

    const conversationId = currentId || addConversation()
    const userMessage = { role: 'user', content: input, timestamp: new Date() }
    pushMessage(conversationId, userMessage)
    setInput('')
    setLoading(true)

    abortRef.current = new AbortController()

    try {
      const currentConversation = conversations.find(c => c.id === conversationId)
      const messages = currentConversation ? [...currentConversation.messages, { role: 'user', content: input }] : [{ role: 'user', content: input }]
      
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          messages: messages,
          model: model,
          rag_only: ragOnly,
          agent_prompt: agentPrompt,
          temperature: 0.7,
        }),
        signal: abortRef.current.signal,
      })

      if (!response.ok) throw new Error('Chat request failed')

      const reader = response.body?.getReader()
      if (!reader) throw new Error('No response body')

      let assistantMessage = { role: 'assistant', content: '', timestamp: new Date() }
      pushMessage(conversationId, assistantMessage)

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        const chunk = new TextDecoder().decode(value)
        const lines = chunk.split('\n')

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6)
            if (data === '[DONE]') break

            try {
              const parsed = JSON.parse(data)
              if (parsed.type === 'token' && parsed.payload) {
                assistantMessage.content += parsed.payload
                // Update the existing assistant message instead of adding new ones
                replaceLastAssistant(conversationId, assistantMessage.content)
              }
            } catch (e) {
              // Ignore parsing errors for incomplete chunks
            }
          }
        }
      }
    } catch (error) {
      if (error instanceof Error && error.name === 'AbortError') {
        console.log('Request aborted')
      } else {
        console.error('Chat error:', error)
        pushMessage(conversationId, { role: 'assistant', content: 'Sorry, there was an error processing your request.', timestamp: new Date() })
      }
    } finally {
      setLoading(false)
      abortRef.current = null
    }
  }

  const handleLogout = () => {
    logout()
    window.location.href = '/'
  }

  const handleModelToggle = (newIsLocal: boolean) => {
    setIsLocal(newIsLocal)
    if (newIsLocal) {
      // Switch to local (Ollama) - use first available model
      if (availableModels.length > 0) {
        setModel(availableModels[0].id)
      } else {
        // If no models available, try to fetch them
        fetch('/api/models/ollama/list')
          .then(response => response.json())
          .then(data => {
            if (data.models && data.models.length > 0) {
              setAvailableModels(data.models)
              setModel(data.models[0].id)
            }
          })
          .catch(error => {
            console.error('Error fetching Ollama models:', error)
            setModel('ollama:qwen2.5:1.5b') // fallback
          })
      }
    } else {
      // Switch to cloud (OpenAI)
      setModel('openai:gpt-4o-mini')
    }
  }

  const [timeline, setTimeline] = useState<any[]>([])
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    // Don't scroll if we're showing the welcome message (no current conversation)
    if (!currentId) return
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  const checkScrollNeeded = () => {
    const mainElement = document.querySelector('main')
    if (mainElement) {
      const hasOverflow = mainElement.scrollHeight > mainElement.clientHeight
      setShowScrollbar(hasOverflow)
    }
  }

  useEffect(() => {
    // Only scroll to bottom if there are messages in the current conversation
    const currentConversation = conversations.find(c => c.id === currentId)
    if (currentConversation && currentConversation.messages.length > 0) {
      scrollToBottom()
    }
    
    // Check if scrollbar is needed after a short delay to allow DOM updates
    const timer = setTimeout(checkScrollNeeded, 100)
    return () => clearTimeout(timer)
  }, [conversations, currentId, loading])

  // Check Ollama availability and fetch models on component mount
  useEffect(() => {
    const checkOllamaAndFetchModels = async () => {
      try {
        // Check if Ollama is available
        const availabilityResponse = await fetch('/api/models/ollama/check')
        const availabilityData = await availabilityResponse.json()
        setOllamaAvailable(availabilityData.available)

        if (availabilityData.available) {
          // Fetch available Ollama models
          const modelsResponse = await fetch('/api/models/ollama/list')
          const modelsData = await modelsResponse.json()
          setAvailableModels(modelsData.models)
          
          // Set default model to first available Ollama model
          if (modelsData.models.length > 0) {
            setModel(modelsData.models[0].id)
          }
        } else {
          // If Ollama not available, show warning and switch to cloud
          console.warn('Ollama service not available:', availabilityData.message)
          setIsLocal(false)
          setModel('openai:gpt-4o-mini')
        }
      } catch (error) {
        console.error('Error checking Ollama availability:', error)
        setOllamaAvailable(false)
        setIsLocal(false)
        setModel('openai:gpt-4o-mini')
      }
    }

    checkOllamaAndFetchModels()
  }, [])

  // Clear existing conversations on mount to show welcome text
  useEffect(() => {
    // Clear any existing conversations to show welcome text
    setCurrent(null)
  }, [setCurrent])

  // Check scroll needs on mount and window resize
  useEffect(() => {
    checkScrollNeeded()
    
    const handleResize = () => {
      setTimeout(checkScrollNeeded, 100)
    }
    
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [])

  // Get current conversation messages
  const currentConversation = conversations.find(c => c.id === currentId)
  const hasMessages = currentConversation && currentConversation.messages.length > 0

  return (
    <div className="relative flex h-[100svh]">
      <Sidebar
        isOpen={sidebarOpen}
        onToggle={() => setSidebarOpen(s => !s)}
      />
      <div className="flex-1 flex flex-col">
        {/* Warning banner when Ollama is not available */}
        {ollamaAvailable === false && (
          <div className="bg-yellow-900/20 border-b border-yellow-700/50 p-2 text-center">
            <div className="text-yellow-300 text-sm">
              ⚠️ Ollama service is not running. Local models are disabled. Using cloud models.
            </div>
          </div>
        )}
        
        <header className="border-b border-neutral-800 p-3 flex items-center justify-between bg-neutral-900/80 backdrop-blur-sm sticky top-0 z-30">
          <div className="flex items-center gap-3">
            <button 
              onClick={() => setSidebarOpen(s => !s)} 
              className="p-2 rounded-lg border border-neutral-700 bg-neutral-900/50 text-white hover:bg-neutral-800 hover:border-neutral-600 transition-all duration-200 backdrop-blur-sm"
            >
              ☰
            </button>
            <div className="ml-2">
              <Logo size="sm" />
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            {/* Model Type Toggle - Floating Style */}
            <div className="flex items-center gap-2">
              <span className="text-sm text-neutral-400 font-medium">Model Type:</span>
              <div className="flex bg-neutral-800/50 backdrop-blur-sm rounded-lg p-1 border border-neutral-700">
                <button
                  onClick={() => handleModelToggle(true)}
                  disabled={ollamaAvailable === false}
                  className={`px-4 py-2 text-sm font-medium rounded-md transition-all duration-200 ${
                    isLocal
                      ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white shadow-lg'
                      : 'text-neutral-400 hover:text-neutral-200 hover:bg-neutral-700/50'
                  } ${ollamaAvailable === false ? 'opacity-50 cursor-not-allowed' : ''}`}
                >
                  Local
                </button>
                <button
                  onClick={() => handleModelToggle(false)}
                  disabled={ollamaAvailable === false}
                  className={`px-4 py-2 text-sm font-medium rounded-md transition-all duration-200 ${
                    !isLocal
                      ? 'bg-gradient-to-r from-purple-600 to-purple-700 text-white shadow-lg'
                      : 'text-neutral-400 hover:text-neutral-200 hover:bg-neutral-700/50'
                  } ${ollamaAvailable === false ? 'opacity-50 cursor-not-allowed' : ''}`}
                >
                  Cloud
                </button>
              </div>
            </div>
            
            {/* Model Selector - Floating Style */}
            <div className="relative">
              <select
                className="appearance-none bg-neutral-800/50 backdrop-blur-sm border border-neutral-700 text-neutral-100 rounded-lg px-4 py-2 pr-8 text-sm font-medium hover:bg-neutral-700/50 transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                value={model}
                onChange={(e) => setModel(e.target.value)}
              >
                {isLocal ? (
                  availableModels.map((m: any) => (
                    <option key={m.id} value={m.id}>{m.label}</option>
                  ))
                ) : (
                  <option value="openai:gpt-4o-mini">OpenAI: gpt-4o-mini</option>
                )}
              </select>
              <div className="absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none">
                <svg className="w-4 h-4 text-neutral-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </div>
            
            {/* Action Buttons - Floating Style */}
            <div className="flex items-center gap-2">
              <button 
                onClick={() => setPromptOpen(true)}
                className="px-4 py-2 rounded-lg border border-neutral-700 bg-neutral-800/50 backdrop-blur-sm text-neutral-100 hover:bg-neutral-700 hover:border-neutral-600 text-sm font-medium transition-all duration-200"
              >
                Edit Agent Prompt
              </button>
              <button 
                onClick={handleLogout}
                className="px-4 py-2 rounded-lg border border-red-700/50 bg-red-900/30 backdrop-blur-sm text-red-100 hover:bg-red-900/50 hover:border-red-600 text-sm font-medium transition-all duration-200"
              >
                Logout
              </button>
            </div>
          </div>
        </header>
        
        {/* Centered chat area with exact input width */}
        <main className={`flex-1 overflow-y-auto bg-neutral-950 chat-container ${!showScrollbar ? 'no-scroll' : ''}`}>
          {!hasMessages && (
            <div className="h-full w-full flex items-center justify-center">
              <div className="text-center space-y-4">
                <div className="text-5xl font-bold bg-gradient-to-r from-blue-500 to-purple-600 bg-clip-text text-transparent">
                  Hello, {username || 'User'}
                </div>
                <div className="text-lg text-neutral-400 max-w-md">
                  Ready to explore ideas together? Ask me anything and let's create something amazing.
                </div>
              </div>
            </div>
          )}
          
          {/* Chat messages container - centered with input width */}
          {hasMessages && (
            <div className="flex flex-col items-center min-h-full pb-40">
              <div className="w-[min(92vw,850px)] max-w-full px-4 space-y-6 pt-4">
                {(currentConversation?.messages || []).map((m, idx) => (
                  <div key={idx} className="flex justify-start animate-in fade-in slide-in-from-bottom-2 duration-300">
                    <div className="max-w-[85%] text-left">
                      {/* User messages - left aligned, bold and bright */}
                      {m.role === 'user' && (
                        <div className="inline-block text-white text-lg leading-relaxed font-bold">
                          {m.content}
                        </div>
                      )}
                      
                      {/* Assistant messages - left aligned, lighter color */}
                      {m.role === 'assistant' && (
                        <div className="markdown-content">
                          <ReactMarkdown remarkPlugins={[remarkGfm]}>{m.content}</ReactMarkdown>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
                
                {/* Loading indicator */}
                {loading && (
                  <div className="flex justify-start">
                    <div className="max-w-[85%]">
                      <div className="inline-flex items-center gap-2 text-neutral-400">
                        <div className="w-2 h-2 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full typing-dot"></div>
                        <div className="w-2 h-2 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full typing-dot"></div>
                        <div className="w-2 h-2 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full typing-dot"></div>
                      </div>
                    </div>
                  </div>
                )}
                
                {/* Scroll target for auto-scroll - only when there are messages */}
                {currentId && (currentConversation?.messages || []).length > 0 && (
                  <div ref={messagesEndRef} />
                )}
              </div>
            </div>
          )}
        </main>
        
        {/* Floating composer */}
        <div className="fixed left-1/2 -translate-x-1/2 bottom-20 w-[min(92vw,850px)] z-40">
          <form onSubmit={handleSubmit} className="flex items-center gap-3 bg-neutral-900/90 backdrop-blur-sm border border-neutral-800 rounded-full px-6 py-3 shadow-2xl">
            <input
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && handleSubmit(e)}
              placeholder="Ask anything..."
              className="flex-1 bg-transparent outline-none text-neutral-100 placeholder:text-neutral-500 text-lg"
            />
            <button 
              type="submit" 
              disabled={loading || !input.trim()} 
              className="px-6 py-2 bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-500 hover:to-blue-600 text-white rounded-full font-medium transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Send
            </button>
          </form>
        </div>

        {/* Bottom toolbar for actions/toggles - Floating Style */}
        <div className="fixed right-6 bottom-6 z-40">
          <div className="flex items-center gap-3 bg-neutral-900/90 backdrop-blur-sm border border-neutral-800 rounded-full px-4 py-2 shadow-2xl">
            <ToggleSwitch ragOnly={ragOnly} onChange={setRagOnly} compact />
            <button 
              onClick={() => setPromptOpen(true)} 
              className="px-3 py-1.5 rounded-full text-xs font-medium border border-neutral-700 bg-neutral-800/50 text-neutral-100 hover:bg-neutral-700 hover:border-neutral-600 transition-all duration-200"
            >
              Prompt
            </button>
            <button 
              onClick={() => abortRef.current?.abort()} 
              disabled={!loading} 
              className="px-3 py-1.5 rounded-full text-xs font-medium border border-red-700/50 text-red-100 bg-red-900/30 hover:bg-red-900/50 hover:border-red-600 transition-all duration-200 disabled:opacity-40 disabled:cursor-not-allowed"
            >
              Stop
            </button>
          </div>
        </div>

        <PromptModal open={promptOpen} value={agentPrompt} onClose={() => setPromptOpen(false)} onSave={setAgentPrompt} />
      </div>
    </div>
  )
}


