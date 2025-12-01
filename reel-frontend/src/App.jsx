import { useState, useEffect } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [newsSummary, setNewsSummary] = useState('')
  const [numScenes, setNumScenes] = useState(5)
  const [loading, setLoading] = useState(false)
  const [jobId, setJobId] = useState(null)
  const [jobStatus, setJobStatus] = useState(null)
  const [error, setError] = useState(null)

  // Sample news summary for testing
  const sampleNews = `Breaking News: Revolutionary AI technology has transformed the video creation industry. 
Companies are now able to generate high-quality video content from simple text descriptions. 
This groundbreaking development is expected to revolutionize content creation across social media platforms. 
Industry experts predict this will democratize video production for creators worldwide. 
The technology combines advanced language models with state-of-the-art image generation capabilities.`

  const handleGenerate = async () => {
    if (!newsSummary.trim()) {
      setError('Please enter a news summary')
      return
    }

    setLoading(true)
    setError(null)
    setJobStatus(null)

    try {
      const response = await axios.post('/api/generate_reel', {
        news_summary: newsSummary,
        num_scenes: parseInt(numScenes)
      })

      setJobId(response.data.job_id)
      console.log('Job started:', response.data.job_id)
    } catch (err) {
      console.error('Error starting job:', err)
      setError(err.response?.data?.error || err.message || 'Failed to start generation')
      setLoading(false)
    }
  }

  // Poll job status
  useEffect(() => {
    if (!jobId || !loading) return

    const pollInterval = setInterval(async () => {
      try {
        const response = await axios.get(`/api/job_status/${jobId}`)
        const status = response.data

        setJobStatus(status)
        console.log('Job status:', status)

        if (status.status === 'completed') {
          setLoading(false)
          clearInterval(pollInterval)
        } else if (status.status === 'failed') {
          setLoading(false)
          setError(status.error || 'Generation failed')
          clearInterval(pollInterval)
        }
      } catch (err) {
        console.error('Error polling status:', err)
        setError('Failed to get job status')
        setLoading(false)
        clearInterval(pollInterval)
      }
    }, 3000) // Poll every 3 seconds

    return () => clearInterval(pollInterval)
  }, [jobId, loading])

  const handleReset = () => {
    setJobId(null)
    setJobStatus(null)
    setError(null)
    setLoading(false)
  }

  const loadSample = () => {
    setNewsSummary(sampleNews)
  }

  return (
    <div className="App">
      <header>
        <h1>🎬 AI News Reel Generator</h1>
        <p>Transform news summaries into engaging vertical video reels</p>
      </header>

      <main>
        {!loading && !jobStatus?.video_url && (
          <div className="input-section">
            <div className="form-group">
              <label htmlFor="news-summary">
                News Summary
                <button onClick={loadSample} className="sample-btn">
                  Load Sample
                </button>
              </label>
              <textarea
                id="news-summary"
                placeholder="Enter your news summary here..."
                value={newsSummary}
                onChange={(e) => setNewsSummary(e.target.value)}
              />
            </div>

            <div className="form-group">
              <label htmlFor="num-scenes">Number of Scenes</label>
              <select
                id="num-scenes"
                value={numScenes}
                onChange={(e) => setNumScenes(e.target.value)}
              >
                <option value="3">3 scenes</option>
                <option value="4">4 scenes</option>
                <option value="5">5 scenes</option>
                <option value="6">6 scenes</option>
                <option value="7">7 scenes</option>
                <option value="8">8 scenes</option>
              </select>
            </div>

            <button 
              onClick={handleGenerate} 
              className="generate-btn"
              disabled={loading}
            >
              Generate Reel
            </button>
          </div>
        )}

        {loading && (
          <div className="loading-section">
            <div className="spinner"></div>
            <h2>Generating Your Reel...</h2>
            {jobStatus && (
              <>
                <div className="progress-bar">
                  <div 
                    className="progress-fill" 
                    style={{ width: `${jobStatus.progress}%` }}
                  ></div>
                </div>
                <p className="status-text">{jobStatus.current_step}</p>
                <p className="progress-text">{jobStatus.progress}%</p>
                {jobStatus.num_scenes && (
                  <p className="info-text">Creating {jobStatus.num_scenes} scenes...</p>
                )}
              </>
            )}
          </div>
        )}

        {error && (
          <div className="error-section">
            <h2>❌ Error</h2>
            <p>{error}</p>
            <button onClick={handleReset} className="reset-btn">
              Try Again
            </button>
          </div>
        )}

        {jobStatus?.video_url && (
          <div className="result-section">
            <h2>✅ Reel Generated Successfully!</h2>
            
            {jobStatus.video_url.startsWith('http') && (
              <div className="cloud-info">
                <span className="cloud-badge">☁️ Stored in Google Cloud Storage</span>
              </div>
            )}
            
            <div className="video-container">
              <video controls className="reel-video">
                <source src={jobStatus.video_url} type="video/mp4" />
                Your browser does not support the video tag.
              </video>
            </div>

            {jobStatus.scenes && (
              <div className="scenes-info">
                <h3>Scene Breakdown ({jobStatus.scenes.length} scenes)</h3>
                <div className="scenes-list">
                  {jobStatus.scenes.map((scene, index) => (
                    <div key={index} className="scene-card">
                      <div className="scene-number">Scene {scene.scene_number}</div>
                      <div className="scene-narration">{scene.narration}</div>
                      <div className="scene-duration">{scene.duration}s</div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="actions">
              <a 
                href={jobStatus.video_url} 
                download={`reel_${jobId}.mp4`}
                className="download-btn"
              >
                Download Video
              </a>
              <button onClick={handleReset} className="new-btn">
                Create New Reel
              </button>
            </div>
          </div>
        )}
      </main>

      <footer>
        <p>Powered by Google Vertex AI • Gemini 2.0 Flash • Imagen 4.0 Fast • Cloud TTS</p>
      </footer>
    </div>
  )
}

export default App
