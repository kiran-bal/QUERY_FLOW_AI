'use client'

import Link from 'next/link'
import { useAuth } from '@/context/AuthContext'
import LoginForm from '@/components/LoginForm'
import Logo from '@/components/Logo'

export default function HomePage() {
  const { isAuthenticated, login, logout, username } = useAuth()

  if (!isAuthenticated) {
    return <LoginForm onLogin={login} />
  }

  return (
    <main className="min-h-screen flex items-center justify-center bg-neutral-950">
      <div className="max-w-4xl w-full p-8 text-center space-y-12">


        {/* Welcome Message */}
        <div className="space-y-6">
          <div className="text-center">
            <h1 className="text-3xl font-bold text-white mb-2">Welcome back, {username}!</h1>
            <p className="text-neutral-400 text-xl">Modular, fast, and elegant RAG chat.</p>
          </div>
        </div>

        {/* Tile Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-3xl mx-auto">
          {/* Open Chat Tile */}
          <Link 
            href="/chat" 
            className="group relative bg-gradient-to-br from-blue-600/20 to-purple-600/20 border border-blue-500/30 rounded-2xl p-8 hover:from-blue-600/30 hover:to-purple-600/30 hover:border-blue-400/50 transition-all duration-300 hover:scale-105 hover:shadow-2xl hover:shadow-blue-500/20"
          >
            <div className="space-y-4">
              <div className="w-16 h-16 mx-auto bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl flex items-center justify-center text-white text-2xl group-hover:scale-110 transition-transform duration-300">
                💬
              </div>
              <h3 className="text-xl font-bold text-white">Open Chat</h3>
              <p className="text-neutral-400 text-sm">Start a conversation with AI</p>
            </div>
            <div className="absolute inset-0 bg-gradient-to-br from-blue-500/10 to-purple-500/10 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
          </Link>

          {/* Inventories Tile */}
          <Link 
            href="/inventories" 
            className="group relative bg-gradient-to-br from-green-600/20 to-emerald-600/20 border border-green-500/30 rounded-2xl p-8 hover:from-green-600/30 hover:to-emerald-600/30 hover:border-green-400/50 transition-all duration-300 hover:scale-105 hover:shadow-2xl hover:shadow-green-500/20"
          >
            <div className="space-y-4">
              <div className="w-16 h-16 mx-auto bg-gradient-to-br from-green-500 to-emerald-600 rounded-xl flex items-center justify-center text-white text-2xl group-hover:scale-110 transition-transform duration-300">
                📦
              </div>
              <h3 className="text-xl font-bold text-white">Inventories</h3>
              <p className="text-neutral-400 text-sm">Manage your data sources</p>
            </div>
            <div className="absolute inset-0 bg-gradient-to-br from-green-500/10 to-emerald-500/10 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
          </Link>

          {/* Settings Tile */}
          <Link 
            href="/settings" 
            className="group relative bg-gradient-to-br from-orange-600/20 to-red-600/20 border border-orange-500/30 rounded-2xl p-8 hover:from-orange-600/30 hover:to-red-600/30 hover:border-orange-400/50 transition-all duration-300 hover:scale-105 hover:shadow-2xl hover:shadow-orange-500/20"
          >
            <div className="space-y-4">
              <div className="w-16 h-16 mx-auto bg-gradient-to-br from-orange-500 to-red-600 rounded-xl flex items-center justify-center text-white text-2xl group-hover:scale-110 transition-transform duration-300">
                ⚙️
              </div>
              <h3 className="text-xl font-bold text-white">Settings</h3>
              <p className="text-neutral-400 text-sm">Configure your preferences</p>
            </div>
            <div className="absolute inset-0 bg-gradient-to-br from-orange-500/10 to-red-500/10 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
          </Link>
        </div>
      </div>
    </main>
  )
}



