const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001'

export const apiClient = {
  // Document endpoints
  uploadDocument: async (file) => {
    const formData = new FormData()
    formData.append('file', file)

    const controller = new AbortController()
    const timeout = setTimeout(() => controller.abort(), 120000) // 2 minute timeout

    try {
      const response = await fetch(`${API_URL}/api/documents/upload`, {
        method: 'POST',
        body: formData,
        signal: controller.signal,
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || 'Failed to upload document')
      }

      return response.json()
    } finally {
      clearTimeout(timeout)
    }
  },

  listDocuments: async () => {
    const controller = new AbortController()
    const timeout = setTimeout(() => controller.abort(), 30000) // 30 second timeout

    try {
      const response = await fetch(`${API_URL}/api/documents/list`, {
        signal: controller.signal,
      })

      if (!response.ok) {
        throw new Error('Failed to list documents')
      }

      return response.json()
    } finally {
      clearTimeout(timeout)
    }
  },

  deleteDocument: async (docId) => {
    const controller = new AbortController()
    const timeout = setTimeout(() => controller.abort(), 30000) // 30 second timeout

    try {
      const response = await fetch(`${API_URL}/api/documents/delete/${docId}`, {
        method: 'DELETE',
        signal: controller.signal,
      })

      if (!response.ok) {
        throw new Error('Failed to delete document')
      }

      return response.json()
    } finally {
      clearTimeout(timeout)
    }
  },

  // Query endpoints
  askQuestion: async (question) => {
    const controller = new AbortController()
    const timeout = setTimeout(() => controller.abort(), 180000) // 3 minute timeout (BitNet inference can be slow)

    try {
      const response = await fetch(`${API_URL}/api/query/ask`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question }),
        signal: controller.signal,
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || 'Failed to process query')
      }

      return response.json()
    } finally {
      clearTimeout(timeout)
    }
  },

  // Health check
  healthCheck: async () => {
    const controller = new AbortController()
    const timeout = setTimeout(() => controller.abort(), 10000) // 10 second timeout

    try {
      const response = await fetch(`${API_URL}/api/health`, {
        signal: controller.signal,
      })

      if (!response.ok) {
        throw new Error('API is not available')
      }

      return response.json()
    } finally {
      clearTimeout(timeout)
    }
  },
}
