import axios from 'axios'

const apiClient = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor — auto-attach JWT token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor — handle 401 & extract data
apiClient.interceptors.response.use(
  (response) => {
    // Backend wraps everything in { success, data, ... }
    // Return the response data directly
    return response.data
  },
  (error) => {
    if (error.response) {
      const { status } = error.response

      // Token expired or invalid → redirect to login
      if (status === 401) {
        localStorage.removeItem('auth_token')
        localStorage.removeItem('auth_user')
        // Only redirect if not already on login page
        if (window.location.pathname !== '/login') {
          window.location.href = '/login'
        }
      }

      // Extract error message from backend response
      const message =
        error.response.data?.detail ||
        error.response.data?.message ||
        'Terjadi kesalahan pada server.'
      return Promise.reject(new Error(message))
    }

    // Network error
    return Promise.reject(new Error('Tidak dapat terhubung ke server. Periksa koneksi internet Anda.'))
  }
)

export default apiClient
