"use client"
import ProtectedRoute from '@/components/ProtectedRoute'
import Logo from '@/components/Logo'
import { useAuth } from '@/context/AuthContext'
import { useState } from 'react'

export default function SettingsPage() {
  const { logout } = useAuth()
  const [temperature, setTemperature] = useState(0.7)
  const [maxTokens, setMaxTokens] = useState(1000)

  return (
    <ProtectedRoute>
      <div className="min-h-screen bg-neutral-950">
        {/* Header with Logo and Logout */}
        <header className="border-b border-neutral-800 p-3 flex items-center justify-between bg-neutral-900/80 backdrop-blur-sm sticky top-0 z-30">
          <div className="flex items-center gap-3">
            <div className="ml-2">
              <Logo size="sm" />
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            <button
              onClick={logout}
              className="px-4 py-2 rounded-lg border border-red-700/50 bg-red-900/30 backdrop-blur-sm text-red-100 hover:bg-red-900/50 hover:border-red-600 text-sm font-medium transition-all duration-200"
            >
              Logout
            </button>
          </div>
        </header>

        <div className="p-8">
          <div className="max-w-4xl mx-auto">
            {/* Page Title */}
            <div className="mb-8">
              <h1 className="text-3xl font-bold text-white mb-2">Settings</h1>
              <p className="text-neutral-400">Configure your preferences and model settings</p>
            </div>
            
            {/* Settings Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              {/* Model Settings */}
              <div className="bg-neutral-900 border border-neutral-800 rounded-xl p-6">
                <div className="flex items-center gap-3 mb-6">
                  <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
                    🤖
                  </div>
                  <h3 className="text-xl font-semibold text-white">Model Configuration</h3>
                </div>
                
                <div className="space-y-6">
                  <div>
                    <label className="block text-sm font-medium text-neutral-300 mb-3">AI Model</label>
                    <div className="text-sm text-neutral-400 p-3 bg-neutral-800 rounded-lg">
                      Model selection is now available directly in the chat interface
                    </div>
                    <p className="text-xs text-neutral-500 mt-2">Select the AI model for chat responses</p>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-neutral-300 mb-3">
                      Temperature: {temperature}
                    </label>
                    <input
                      type="range"
                      min="0"
                      max="2"
                      step="0.1"
                      value={temperature}
                      onChange={(e) => setTemperature(parseFloat(e.target.value))}
                      className="w-full h-2 bg-neutral-700 rounded-lg appearance-none cursor-pointer slider"
                    />
                    <div className="flex justify-between text-xs text-neutral-500 mt-1">
                      <span>Focused</span>
                      <span>Balanced</span>
                      <span>Creative</span>
                    </div>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-neutral-300 mb-3">
                      Max Tokens: {maxTokens}
                    </label>
                    <input
                      type="range"
                      min="100"
                      max="4000"
                      step="100"
                      value={maxTokens}
                      onChange={(e) => setMaxTokens(parseInt(e.target.value))}
                      className="w-full h-2 bg-neutral-700 rounded-lg appearance-none cursor-pointer slider"
                    />
                    <div className="flex justify-between text-xs text-neutral-500 mt-1">
                      <span>Short</span>
                      <span>Medium</span>
                      <span>Long</span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Chat Settings */}
              <div className="bg-neutral-900 border border-neutral-800 rounded-xl p-6">
                <div className="flex items-center gap-3 mb-6">
                  <div className="w-10 h-10 bg-gradient-to-br from-green-500 to-emerald-600 rounded-lg flex items-center justify-center">
                    💬
                  </div>
                  <h3 className="text-xl font-semibold text-white">Chat Preferences</h3>
                </div>
                
                <div className="space-y-6">
                  <div>
                    <label className="block text-sm font-medium text-neutral-300 mb-3">Default Chat Mode</label>
                    <div className="space-y-3">
                      <label className="flex items-center gap-3 cursor-pointer">
                        <input type="radio" name="chatMode" value="llm" defaultChecked className="w-4 h-4 text-blue-600 bg-neutral-700 border-neutral-600 focus:ring-blue-500" />
                        <span className="text-neutral-300">Direct LLM Chat</span>
                      </label>
                      <label className="flex items-center gap-3 cursor-pointer">
                        <input type="radio" name="chatMode" value="rag" className="w-4 h-4 text-blue-600 bg-neutral-700 border-neutral-600 focus:ring-blue-500" />
                        <span className="text-neutral-300">Knowledge Base Chat</span>
                      </label>
                    </div>
                    <p className="text-xs text-neutral-500 mt-2">Choose your preferred chat mode</p>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-neutral-300 mb-3">Auto-save Conversations</label>
                    <label className="flex items-center gap-3 cursor-pointer">
                      <input type="checkbox" defaultChecked className="w-4 h-4 text-blue-600 bg-neutral-700 border-neutral-600 rounded focus:ring-blue-500" />
                      <span className="text-neutral-300">Save chat history automatically</span>
                    </label>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-neutral-300 mb-3">Streaming Responses</label>
                    <label className="flex items-center gap-3 cursor-pointer">
                      <input type="checkbox" defaultChecked className="w-4 h-4 text-blue-600 bg-neutral-700 border-neutral-600 rounded focus:ring-blue-500" />
                      <span className="text-neutral-300">Show responses as they generate</span>
                    </label>
                  </div>
                </div>
              </div>

              {/* System Settings */}
              <div className="bg-neutral-900 border border-neutral-800 rounded-xl p-6">
                <div className="flex items-center gap-3 mb-6">
                  <div className="w-10 h-10 bg-gradient-to-br from-orange-500 to-red-600 rounded-lg flex items-center justify-center">
                    ⚙️
                  </div>
                  <h3 className="text-xl font-semibold text-white">System Settings</h3>
                </div>
                
                <div className="space-y-6">
                  <div>
                    <label className="block text-sm font-medium text-neutral-300 mb-3">Theme</label>
                    <select className="w-full px-3 py-2 bg-neutral-800 border border-neutral-700 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500">
                      <option value="dark">Dark Theme</option>
                      <option value="light">Light Theme</option>
                      <option value="auto">Auto</option>
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-neutral-300 mb-3">Language</label>
                    <select className="w-full px-3 py-2 bg-neutral-800 border border-neutral-700 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500">
                      <option value="en">English</option>
                      <option value="es">Spanish</option>
                      <option value="fr">French</option>
                      <option value="de">German</option>
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-neutral-300 mb-3">Notifications</label>
                    <label className="flex items-center gap-3 cursor-pointer">
                      <input type="checkbox" defaultChecked className="w-4 h-4 text-blue-600 bg-neutral-700 border-neutral-600 rounded focus:ring-blue-500" />
                      <span className="text-neutral-300">Enable notifications</span>
                    </label>
                  </div>
                </div>
              </div>

              {/* Data Management */}
              <div className="bg-neutral-900 border border-neutral-800 rounded-xl p-6">
                <div className="flex items-center gap-3 mb-6">
                  <div className="w-10 h-10 bg-gradient-to-br from-purple-500 to-pink-600 rounded-lg flex items-center justify-center">
                    🗄️
                  </div>
                  <h3 className="text-xl font-semibold text-white">Data Management</h3>
                </div>
                
                <div className="space-y-6">
                  <div>
                    <button className="w-full px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg transition-colors">
                      Export Chat History
                    </button>
                  </div>
                  
                  <div>
                    <button className="w-full px-4 py-2 bg-green-600 hover:bg-green-500 text-white rounded-lg transition-colors">
                      Backup Settings
                    </button>
                  </div>
                  
                  <div>
                    <button className="w-full px-4 py-2 bg-red-600 hover:bg-red-500 text-white rounded-lg transition-colors">
                      Clear All Data
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  )
}



