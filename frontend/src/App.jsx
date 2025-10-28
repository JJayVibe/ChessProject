import React, { useState, useEffect } from 'react'

function App() {
  const [health, setHealth] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    // Fetch health status from backend
    fetch('/api/health')
      .then(res => res.json())
      .then(data => {
        setHealth(data)
        setLoading(false)
      })
      .catch(err => {
        setError(err.message)
        setLoading(false)
      })
  }, [])

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      <div className="container mx-auto px-4 py-16">
        <header className="text-center mb-12">
          <h1 className="text-5xl font-bold mb-4">
            ♟️ Chess Coach AI
          </h1>
          <p className="text-xl text-gray-400">
            Personal chess improvement dashboard - MVP Phase 1
          </p>
        </header>

        <main className="max-w-2xl mx-auto">
          <div className="bg-gray-800 rounded-lg p-8 shadow-lg">
            <h2 className="text-2xl font-semibold mb-4">System Status</h2>

            {loading && (
              <p className="text-gray-400">Loading system status...</p>
            )}

            {error && (
              <div className="bg-red-900/50 border border-red-500 rounded p-4">
                <p className="text-red-200">Error: {error}</p>
              </div>
            )}

            {health && (
              <div className="space-y-3">
                <StatusItem
                  label="Backend API"
                  status={health.status}
                />
                <StatusItem
                  label="Stockfish Engine"
                  status={health.stockfish}
                  detail={health.stockfish_path}
                />
                <StatusItem
                  label="OpenRouter AI"
                  status={health.openrouter}
                />
                <StatusItem
                  label="Lichess API"
                  status={health.lichess}
                />
              </div>
            )}
          </div>

          <div className="mt-8 text-center text-gray-500">
            <p>Phase 1: Docker Infrastructure Setup ✅</p>
            <p className="text-sm mt-2">
              Next: Phase 2 - Backend Core Development
            </p>
          </div>
        </main>
      </div>
    </div>
  )
}

function StatusItem({ label, status, detail }) {
  const getStatusColor = (status) => {
    if (status === 'ok' || status === 'available' || status === 'configured') {
      return 'text-green-400'
    }
    return 'text-yellow-400'
  }

  return (
    <div className="flex justify-between items-center border-b border-gray-700 pb-2">
      <span className="text-gray-300">{label}</span>
      <div className="text-right">
        <span className={`font-semibold ${getStatusColor(status)}`}>
          {status}
        </span>
        {detail && (
          <p className="text-xs text-gray-500 mt-1">{detail}</p>
        )}
      </div>
    </div>
  )
}

export default App
