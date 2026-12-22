import { createContext, useContext, useEffect, useState } from 'react'
import { api, setAccessToken } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  const logout = () => {
    const refresh = sessionStorage.getItem('refreshToken')
    if (refresh) api.post('/auth/logout/', { refresh }).catch(() => {})
    sessionStorage.removeItem('refreshToken')
    setAccessToken(null)
    setUser(null)
  }

  useEffect(() => {
    const refresh = sessionStorage.getItem('refreshToken')
    if (!refresh) {
      setLoading(false)
      return
    }
    api.post('/auth/token/refresh/', { refresh })
      .then(async ({ data }) => {
        setAccessToken(data.access)
        const profile = await api.get('/auth/profile/')
        setUser(profile.data)
      })
      .catch(logout)
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    window.addEventListener('auth:logout', logout)
    return () => window.removeEventListener('auth:logout', logout)
  }, [])

  const login = async (phone_number, password) => {
    const { data } = await api.post('/auth/login/', { phone_number, password })
    sessionStorage.setItem('refreshToken', data.refresh)
    setAccessToken(data.access)
    const profile = await api.get('/auth/profile/')
    setUser(profile.data)
  }

  const register = async (values) => {
    await api.post('/auth/register/', values)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, register, setUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
