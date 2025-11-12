import { useState, useEffect } from 'react'
import './App.css'

function App() {
  const [connected, setConnected] = useState(false)
  const [inGame, setInGame] = useState(false)
  const [gameData, setGameData] = useState(null)
  const [recommendations, setRecommendations] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  // Check connection status
  const checkStatus = async () => {
    try {
      const response = await fetch('/api/status')
      const data = await response.json()
      setConnected(data.connected)
      if (!data.connected) {
        setError(data.message)
      }
      return data.connected
    } catch (err) {
      setError('Failed to connect to backend server')
      setConnected(false)
      return false
    }
  }

  // Fetch game data
  const fetchGameData = async () => {
    try {
      const response = await fetch('/api/game-data')
      const data = await response.json()
      
      if (data.inGame) {
        setGameData(data)
        setInGame(true)
        setError(null)
        // Fetch recommendations
        fetchRecommendations()
      } else {
        setInGame(false)
        setGameData(null)
        setRecommendations(null)
      }
    } catch (err) {
      setError('Failed to fetch game data')
    }
  }

  // Fetch item recommendations
  const fetchRecommendations = async () => {
    try {
      const response = await fetch('/api/recommendations')
      const data = await response.json()
      
      if (!data.error) {
        setRecommendations(data)
      }
    } catch (err) {
      console.error('Failed to fetch recommendations:', err)
    }
  }

  // Initial load
  useEffect(() => {
    const initialize = async () => {
      setLoading(true)
      const isConnected = await checkStatus()
      if (isConnected) {
        await fetchGameData()
      }
      setLoading(false)
    }
    
    initialize()
  }, [])

  // Auto-refresh every 5 seconds
  useEffect(() => {
    const interval = setInterval(async () => {
      if (connected) {
        await fetchGameData()
      } else {
        await checkStatus()
      }
    }, 5000)

    return () => clearInterval(interval)
  }, [connected])

  if (loading) {
    return (
      <div className="app">
        <div className="loading">
          <div className="spinner"></div>
          <p>Connecting to League of Legends...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="app">
      <header className="header">
        <h1>⚔️ League of Legends Item Optimizer</h1>
        <div className={`status ${connected ? 'connected' : 'disconnected'}`}>
          <span className="status-dot"></span>
          {connected ? 'Connected' : 'Disconnected'}
        </div>
      </header>

      <main className="main">
        {!connected && (
          <div className="message-box error">
            <h2>❌ Not Connected</h2>
            <p>{error || 'Please start League of Legends client'}</p>
          </div>
        )}

        {connected && !inGame && (
          <div className="message-box info">
            <h2>🎮 Waiting for Game</h2>
            <p>Start a game to see item recommendations</p>
            <p className="sub-text">The app will automatically detect when you enter a game</p>
          </div>
        )}

        {connected && inGame && gameData && (
          <div className="game-container">
            <div className="section">
              <h2>🎯 Enemy Team</h2>
              <div className="champions-grid">
                {gameData.enemies?.map((enemy, index) => (
                  <div key={index} className="champion-card">
                    {enemy.championImage && (
                      <img 
                        src={enemy.championImage} 
                        alt={enemy.championName} 
                        className="champion-image"
                      />
                    )}
                    <div className="champion-name">{enemy.championName}</div>
                    <div className="summoner-name">{enemy.summonerName}</div>
                    {enemy.items && enemy.items.length > 0 && (
                      <div className="items">
                        {enemy.items.map((item, i) => (
                          <div key={i} className="item" title={item.name}>
                            {item.image && (
                              <img 
                                src={item.image} 
                                alt={item.name} 
                                className="item-image"
                              />
                            )}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {recommendations && (
              <div className="section recommendations">
                <h2>💡 Recommended Items</h2>
                {recommendations.playerChampion && (
                  <p className="player-info">
                    Playing as: <strong>{recommendations.playerChampion}</strong>
                  </p>
                )}
                
                {recommendations.recommendations?.reasoning && 
                 recommendations.recommendations.reasoning.length > 0 && (
                  <div className="reasoning">
                    <h3>Analysis:</h3>
                    <ul>
                      {recommendations.recommendations.reasoning.map((reason, i) => (
                        <li key={i}>{reason}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {recommendations.recommendations?.core_items && 
                 recommendations.recommendations.core_items.length > 0 && (
                  <div className="items-section">
                    <h3>⭐ Core Items</h3>
                    <div className="items-list">
                      {recommendations.recommendations.core_items.map((item, i) => (
                        <div key={i} className="recommended-item">
                          {item.image && (
                            <img 
                              src={item.image} 
                              alt={item.name} 
                              className="recommended-item-image"
                            />
                          )}
                          <div className="recommended-item-content">
                            <div className="item-name">{item.name}</div>
                            <div className="item-reason">{item.reason}</div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {recommendations.recommendations?.situational_items && 
                 recommendations.recommendations.situational_items.length > 0 && (
                  <div className="items-section">
                    <h3>🔧 Situational Items</h3>
                    <div className="items-list">
                      {recommendations.recommendations.situational_items.map((item, i) => (
                        <div key={i} className="recommended-item situational">
                          {item.image && (
                            <img 
                              src={item.image} 
                              alt={item.name} 
                              className="recommended-item-image"
                            />
                          )}
                          <div className="recommended-item-content">
                            <div className="item-name">{item.name}</div>
                            <div className="item-reason">{item.reason}</div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </main>

      <footer className="footer">
        <p>Auto-refreshing every 5 seconds • Made for League of Legends</p>
      </footer>
    </div>
  )
}

export default App
