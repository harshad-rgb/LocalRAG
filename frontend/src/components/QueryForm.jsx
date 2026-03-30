import { useState } from 'react'

function QueryForm({ onSubmit, loading }) {
  const [question, setQuestion] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (question.trim()) {
      onSubmit(question)
      setQuestion('')
    }
  }

  return (
    <form className="query-form" onSubmit={handleSubmit}>
      <div className="form-group">
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about your documents..."
          disabled={loading}
          rows="3"
        />
      </div>
      <button
        type="submit"
        className="btn btn-primary"
        disabled={loading || !question.trim()}
      >
        {loading ? 'Searching...' : 'Ask Question'}
      </button>
    </form>
  )
}

export default QueryForm
