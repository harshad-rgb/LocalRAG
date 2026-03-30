const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const apiClient = {
  // Document endpoints
  uploadDocument: async (file) => {
    const formData = new FormData()
    formData.append('file', file)

    const response = await fetch(`${API_URL}/api/documents/upload`, {
      method: 'POST',
      body: formData,
    })

    if (!response.ok) {
      throw new Error('Failed to upload document')
    }

    return response.json()
  },

  listDocuments: async () => {
    const response = await fetch(`${API_URL}/api/documents/list`)

    if (!response.ok) {
      throw new Error('Failed to list documents')
    }

    return response.json()
  },

  deleteDocument: async (docId) => {
    const response = await fetch(`${API_URL}/api/documents/delete/${docId}`, {
      method: 'DELETE',
    })

    if (!response.ok) {
      throw new Error('Failed to delete document')
    }

    return response.json()
  },

  // Query endpoints
  askQuestion: async (question) => {
    const response = await fetch(`${API_URL}/api/query/ask`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ question }),
    })

    if (!response.ok) {
      throw new Error('Failed to process query')
    }

    return response.json()
  },

  // Health check
  healthCheck: async () => {
    const response = await fetch(`${API_URL}/api/health`)

    if (!response.ok) {
      throw new Error('API is not available')
    }

    return response.json()
  },
}
