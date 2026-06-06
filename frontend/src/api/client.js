import axios from 'axios'

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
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

      // Extract error message from backend response.
      // Backend wraps errors as: { success: false, error: { code, message, ... } }
      // FastAPI validation errors use: { detail: "..." } or { detail: [...] }
      const data = error.response.data
      const message =
        data?.error?.message ||          // AppError format: { error: { message } }
        data?.detail ||                  // FastAPI default / HTTPException format
        data?.message ||                 // fallback for plain { message } shapes
        'Terjadi kesalahan pada server.'
      const err = new Error(message)
      err.status = status
      err.responseData = data
      return Promise.reject(err)
    }

    // Network error
    return Promise.reject(new Error('Tidak dapat terhubung ke server. Periksa koneksi internet Anda.'))
  }
)

export default apiClient
