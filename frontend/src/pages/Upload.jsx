import { useState, useEffect } from 'react'
import { apiClient } from '../api/client'
import '../styles/Upload.css'

function Upload({ onDocumentsUpdate }) {
  const [documents, setDocuments] = useState([])
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [dragActive, setDragActive] = useState(false)

  useEffect(() => {
    loadDocuments()
  }, [])

  const loadDocuments = async () => {
    try {
      const response = await apiClient.listDocuments()
      setDocuments(response.documents)
      onDocumentsUpdate(response.documents)
    } catch (error) {
      console.error('Error loading documents:', error)
      setMessage('Error loading documents: ' + error.message)
    }
  }

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFiles(e.dataTransfer.files[0])
    }
  }

  const handleFileInput = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFiles(e.target.files[0])
    }
  }

  const handleFiles = async (file) => {
    // Validate file type
    const validTypes = ['.pdf', '.docx', '.txt']
    const fileName = file.name
    const fileExt = fileName.substring(fileName.lastIndexOf('.')).toLowerCase()

    if (!validTypes.includes(fileExt)) {
      setMessage(`Invalid file type. Supported: PDF, DOCX, TXT`)
      return
    }

    setLoading(true)
    setMessage('')

    try {
      const response = await apiClient.uploadDocument(file)
      setMessage(`✓ ${response.filename} uploaded successfully! (${response.chunks_created} chunks)`)
      loadDocuments()
    } catch (error) {
      setMessage(`✗ Error uploading file: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (docId) => {
    if (!confirm('Are you sure you want to delete this document?')) {
      return
    }

    try {
      await apiClient.deleteDocument(docId)
      setMessage('Document deleted successfully')
      loadDocuments()
    } catch (error) {
      setMessage('Error deleting document: ' + error.message)
    }
  }

  return (
    <div className="upload-container">
      <div className="card">
        <h2>Upload Documents</h2>
        <p>Supported formats: PDF, DOCX, TXT</p>

        <div
          className={`drop-zone ${dragActive ? 'active' : ''}`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
        >
          <input
            type="file"
            id="file-input"
            onChange={handleFileInput}
            accept=".pdf,.docx,.txt"
            disabled={loading}
            style={{ display: 'none' }}
          />
          <label htmlFor="file-input" className="drop-label">
            <div className="drop-icon">📄</div>
            <div className="drop-text">
              Drag and drop files here or click to select
            </div>
            <div className="drop-hint">PDF, DOCX, or TXT files</div>
          </label>
        </div>

        {message && (
          <div className={`message ${message.includes('✓') ? 'success' : 'error'}`}>
            {message}
          </div>
        )}

        {loading && (
          <div className="loading-info">
            <p>⏳ Processing document...</p>
            <p style={{ fontSize: '0.9em', color: '#666' }}>
              This may take 1-2 minutes on first upload while downloading the embedding model.
            </p>
          </div>
        )}
      </div>

      <div className="card">
        <h3>Uploaded Documents ({documents.length})</h3>
        {documents.length === 0 ? (
          <p className="empty-state">No documents uploaded yet. Upload your first document above!</p>
        ) : (
          <div className="documents-list">
            {documents.map((doc) => (
              <div key={doc.doc_id} className="document-item">
                <div className="doc-info">
                  <div className="doc-name">📘 {doc.filename}</div>
                  <div className="doc-meta">{doc.chunk_count} chunks</div>
                </div>
                <button
                  className="btn btn-secondary"
                  onClick={() => handleDelete(doc.doc_id)}
                  disabled={loading}
                >
                  Delete
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default Upload
