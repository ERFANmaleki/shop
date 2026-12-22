import axios from 'axios'

export const API_BASE_URL = import.meta.env.VITE_API_URL || '/api'
export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

let accessToken = null
let refreshPromise = null

export function setAccessToken(token) {
  accessToken = token
}

api.interceptors.request.use((config) => {
  if (accessToken) config.headers.Authorization = `Bearer ${accessToken}`
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config
    if (error.response?.status !== 401 || original?._retry) {
      return Promise.reject(error)
    }
    original._retry = true
    const refresh = sessionStorage.getItem('refreshToken')
    if (!refresh) {
      setAccessToken(null)
      window.dispatchEvent(new Event('auth:logout'))
      return Promise.reject(error)
    }
    try {
      refreshPromise ||= api.post('/auth/token/refresh/', { refresh })
      const response = await refreshPromise
      refreshPromise = null
      setAccessToken(response.data.access)
      original.headers.Authorization = `Bearer ${response.data.access}`
      return api(original)
    } catch (refreshError) {
      refreshPromise = null
      sessionStorage.removeItem('refreshToken')
      setAccessToken(null)
      window.dispatchEvent(new Event('auth:logout'))
      return Promise.reject(refreshError)
    }
  },
)
