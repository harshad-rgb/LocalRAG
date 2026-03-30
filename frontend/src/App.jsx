import { useState } from 'react'
import Upload from './pages/Upload'
import Query from './pages/Query'
import './App.css'

function App() {
  const [activeTab, setActiveTab] = useState('query')
  const [documents, setDocuments] = useState([])

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>Local RAG - Classroom AI</h1>
        <p>Upload documents and ask questions powered by BitNet</p>
      </header>

      <nav className="app-nav">
        <button
          className={`nav-btn ${activeTab === 'query' ? 'active' : ''}`}
          onClick={() => setActiveTab('query')}
        >
          Ask Questions
        </button>
        <button
          className={`nav-btn ${activeTab === 'upload' ? 'active' : ''}`}
          onClick={() => setActiveTab('upload')}
        >
          Upload Documents
        </button>
      </nav>

      <main className="app-main">
        {activeTab === 'query' && <Query />}
        {activeTab === 'upload' && <Upload onDocumentsUpdate={setDocuments} />}
      </main>

      <footer className="app-footer">
        <p>Powered by BitNet 1.58-bit LLM | Local RAG System</p>
      </footer>
    </div>
  )
}

export default App
