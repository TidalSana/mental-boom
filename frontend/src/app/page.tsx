"use client"

import { useState } from "react"

export default function Home() {
  const [summonerName, setSummonerName] = useState("")
  const [region, setRegion] = useState("na1")
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState<string | null>(null)

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${apiUrl}/api/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          summoner_name: summonerName,
          region,
          game_count: 5
        })
      })

      if (!response.ok) {
        throw new Error("Failed to analyze")
      }

      const data = await response.json()
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong")
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="min-h-screen bg-gradient-to-b from-gray-900 to-black text-white">
      <div className="container mx-auto px-4 py-16 max-w-4xl">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-6xl font-bold mb-4 bg-gradient-to-r from-red-500 to-orange-500 bg-clip-text text-transparent">
            mental-boom
          </h1>
          <p className="text-xl text-gray-400">
            You mental boomed this week. We'll show you exactly when.
          </p>
        </div>

        {/* Search Form */}
        <form onSubmit={handleAnalyze} className="mb-8">
          <div className="flex flex-col sm:flex-row gap-4">
            <input
              type="text"
              placeholder="Summoner Name"
              value={summonerName}
              onChange={(e) => setSummonerName(e.target.value)}
              className="flex-1 px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-red-500"
              required
            />
            <select
              value={region}
              onChange={(e) => setRegion(e.target.value)}
              className="px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-red-500"
            >
              <option value="na1">NA</option>
              <option value="euw1">EUW</option>
              <option value="eun1">EUNE</option>
              <option value="kr">KR</option>
              <option value="br1">BR</option>
              <option value="jp1">JP</option>
              <option value="la1">LAN</option>
              <option value="la2">LAS</option>
              <option value="oc1">OCE</option>
              <option value="tr1">TR</option>
              <option value="ru">RU</option>
            </select>
            <button
              type="submit"
              disabled={loading}
              className="px-8 py-3 bg-gradient-to-r from-red-500 to-orange-500 rounded-lg font-semibold hover:from-red-600 hover:to-orange-600 disabled:opacity-50 disabled:cursor-not-allowed transition"
            >
              {loading ? "Analyzing..." : "Find My Boom"}
            </button>
          </div>
        </form>

        {/* Error */}
        {error && (
          <div className="p-4 bg-red-500/10 border border-red-500 rounded-lg text-red-500 mb-8">
            {error}
          </div>
        )}

        {/* Results */}
        {result && (
          <div className="space-y-6">
            {/* Boom Score */}
            <div className="p-8 bg-gray-800 rounded-lg border border-gray-700 text-center">
              <h2 className="text-2xl font-bold mb-2">Boom Score</h2>
              <div className="text-7xl font-bold bg-gradient-to-r from-red-500 to-orange-500 bg-clip-text text-transparent">
                {result.analysis.boom_score.toFixed(1)}/10
              </div>
              <p className="text-gray-400 mt-2">{result.analysis.boom_moment}</p>
            </div>

            {/* Roast */}
            <div className="p-6 bg-gradient-to-br from-red-500/10 to-orange-500/10 border border-red-500/50 rounded-lg">
              <h3 className="text-xl font-bold mb-2 text-red-400">🔥 The Roast</h3>
              <p className="text-lg">{result.analysis.roast}</p>
            </div>

            {/* Analysis */}
            <div className="p-6 bg-gray-800 rounded-lg border border-gray-700">
              <h3 className="text-xl font-bold mb-2">📊 Analysis</h3>
              <p>{result.analysis.analysis}</p>
            </div>

            {/* Advice */}
            <div className="p-6 bg-gray-800 rounded-lg border border-gray-700">
              <h3 className="text-xl font-bold mb-2">💡 Advice</h3>
              <ul className="space-y-2">
                {result.analysis.advice.map((tip: string, i: number) => (
                  <li key={i} className="flex items-start">
                    <span className="text-green-500 mr-2">✓</span>
                    <span>{tip}</span>
                  </li>
                ))}
              </ul>
            </div>

            {/* Games */}
            <div className="p-6 bg-gray-800 rounded-lg border border-gray-700">
              <h3 className="text-xl font-bold mb-4">Recent Games</h3>
              <div className="space-y-2">
                {result.games.map((game: any, i: number) => (
                  <div
                    key={game.match_id}
                    className={`p-4 rounded-lg border ${
                      game.win
                        ? "bg-blue-500/10 border-blue-500/50"
                        : "bg-red-500/10 border-red-500/50"
                    }`}
                  >
                    <div className="flex justify-between items-center">
                      <div>
                        <span className="font-bold">{game.champion}</span>
                        <span className="mx-2">•</span>
                        <span>
                          {game.kills}/{game.deaths}/{game.assists}
                        </span>
                      </div>
                      <div className="text-right text-sm">
                        <div>Gold @15: {game.gold_diff_15 > 0 ? "+" : ""}{game.gold_diff_15}</div>
                        <div>Early Deaths: {game.deaths_before_15}</div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </main>
  )
}
