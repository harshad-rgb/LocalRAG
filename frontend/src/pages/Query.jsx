import { useState } from 'react'
import { apiClient } from '../api/client'
import QueryForm from '../components/QueryForm'
import ResultDisplay from '../components/ResultDisplay'
import '../styles/Query.css'

function Query() {
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleQuery = async (question) => {
    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await apiClient.askQuestion(question)
      setResult(response)
    } catch (err) {
      setError('Error: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="query-container">
      <div className="card">
        <h2>Ask Your Documents</h2>
        <p>Ask questions about the documents you've uploaded</p>
        <QueryForm onSubmit={handleQuery} loading={loading} />

        {error && <div className="error">{error}</div>}
        {loading && (
          <div className="loading">
            <p>🔍 Searching documents and generating answer...</p>
            <p style={{ fontSize: '0.9em', color: '#666', marginTop: '0.5em' }}>
              This may take 1-2 minutes on first query while downloading the embedding model.
            </p>
          </div>
        )}
      </div>

      {result && <div className="card"><ResultDisplay result={result} /></div>}
    </div>
  )
}

export default Query
