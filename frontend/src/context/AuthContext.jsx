import { useEffect, useState } from 'react'
import { apiRequest } from '../api/client'
import { AuthContext } from './useAuth'

const TOKEN_STORAGE_KEY = 'aster_access_token'

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_STORAGE_KEY) || '')
  const [user, setUser] = useState(null)
  const [verifiedToken, setVerifiedToken] = useState('')

  useEffect(() => {
    let active = true
    if (!token) return

    apiRequest('/api/v1/auth/me', { token })
      .then((me) => {
        if (active) {
          setUser(me)
          setVerifiedToken(token)
        }
      })
      .catch(() => {
        if (active) {
          localStorage.removeItem(TOKEN_STORAGE_KEY)
          setToken('')
          setUser(null)
          setVerifiedToken('')
        }
      })

    return () => {
      active = false
    }
  }, [token])

  const loading = Boolean(token && verifiedToken !== token)

  const persistSession = (authResponse) => {
    localStorage.setItem(TOKEN_STORAGE_KEY, authResponse.access_token)
    setToken(authResponse.access_token)
    setUser(authResponse.user)
    setVerifiedToken(authResponse.access_token)
  }

  const login = async (email, password) => {
    const data = await apiRequest('/api/v1/auth/login', {
      method: 'POST',
      body: { email, password },
    })
    persistSession(data)
    return data.user
  }

  const registerStudent = async (payload) => {
    const data = await apiRequest('/api/v1/auth/register', {
      method: 'POST',
      body: payload,
    })
    persistSession(data)
    return data.user
  }

  const logout = () => {
    localStorage.removeItem(TOKEN_STORAGE_KEY)
    setToken('')
    setUser(null)
    setVerifiedToken('')
  }

  return (
    <AuthContext.Provider
      value={{
        token,
        user,
        loading,
        isAuthenticated: Boolean(token && user),
        login,
        registerStudent,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}
