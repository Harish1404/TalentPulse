import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  login as loginService,
  register as registerService,
  tokenManager,
  getUserFromToken,
  isAuthenticated,
} from '../services/auth.js'

const AuthContext = createContext({
  authenticated: false,
  user: null,
  initializing: true,
  error: null,
  login: async () => {},
  register: async () => {},
  logout: () => {},
})

export const AuthProvider = ({ children }) => {
  const navigate = useNavigate()
  const [authenticated, setAuthenticated] = useState(false)
  const [user, setUser] = useState(null)
  const [initializing, setInitializing] = useState(true)
  const [error, setError] = useState(null)

  // Called once on mount to restore session from stored token.
  // Route guards in App.jsx handle navigation — no navigate() needed here.
  const initAuth = useCallback(() => {
    if (isAuthenticated()) {
      setUser(getUserFromToken())
      setAuthenticated(true)
    } else {
      tokenManager.clearTokens()
      setUser(null)
      setAuthenticated(false)
    }
    setInitializing(false)
  }, [])

  useEffect(() => {
    initAuth()
  }, [initAuth])

  const login = useCallback(
    async (email, password) => {
      setError(null)
      const response = await loginService({ email, password })
      const accessToken = response.access_token || response.accessToken
      if (!accessToken) {
        throw new Error('Login succeeded but access token is missing.')
      }
      tokenManager.setTokens(accessToken, response.refresh_token || response.refreshToken || '')
      setUser(getUserFromToken())
      setAuthenticated(true)
      navigate('/', { replace: true })
      return response
    },
    [navigate],
  )

  const register = useCallback(
    async (username, email, password) => {
      setError(null)
      const response = await registerService({ username, email, password })
      const accessToken = response.access_token || response.accessToken
      if (accessToken) {
        tokenManager.setTokens(accessToken, response.refresh_token || response.refreshToken || '')
        setUser(getUserFromToken())
        setAuthenticated(true)
        navigate('/', { replace: true })
      }
      return response
    },
    [navigate],
  )

  const logout = useCallback(() => {
    tokenManager.clearTokens()
    setAuthenticated(false)
    setUser(null)
  }, [])

  const value = useMemo(
    () => ({ authenticated, user, initializing, error, login, register, logout, setError }),
    [authenticated, user, initializing, error, login, register, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)
