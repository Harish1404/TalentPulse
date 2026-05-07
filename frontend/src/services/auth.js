import { post } from './axios_instances.js'

const AUTH_SERVICE = 'auth'
const ACCESS_TOKEN_KEY = 'auth_access_token'
const REFRESH_TOKEN_KEY = 'auth_refresh_token'

export async function register({ username, email, password }) {
  return post(AUTH_SERVICE, '/register', { username, email, password })
}

export async function login({ email, password }) {
  return post(AUTH_SERVICE, '/login', { email, password })
}

const tokenManager = {
  getAccessToken: () => localStorage.getItem(ACCESS_TOKEN_KEY),
  getRefreshToken: () => localStorage.getItem(REFRESH_TOKEN_KEY),
  setTokens: (accessToken, refreshToken) => {
    if (accessToken) {
      localStorage.setItem(ACCESS_TOKEN_KEY, accessToken)
    }
    if (refreshToken) {
      localStorage.setItem(REFRESH_TOKEN_KEY, refreshToken)
    }
  },
  clearTokens: () => {
    localStorage.removeItem(ACCESS_TOKEN_KEY)
    localStorage.removeItem(REFRESH_TOKEN_KEY)
  },
  isTokenExpired: (token) => {
    if (!token) return true
    try {
      const payload = JSON.parse(atob(token.split('.')[1]))
      return payload.exp * 1000 < Date.now()
    } catch {
      return true
    }
  },
  getRoleFromToken: (token = null) => {
    const accessToken = token || tokenManager.getAccessToken()
    if (!accessToken) return null
    try {
      const payload = JSON.parse(atob(accessToken.split('.')[1]))
      return payload.role || payload.roles || payload.scope || null
    } catch {
      return null
    }
  },
}

export const isAuthenticated = () => {
  const accessToken = tokenManager.getAccessToken()
  return Boolean(accessToken) && !tokenManager.isTokenExpired(accessToken)
}

export const getUserFromToken = () => {
  const accessToken = tokenManager.getAccessToken()
  if (!accessToken) return null

  try {
    const payload = JSON.parse(atob(accessToken.split('.')[1]))
    return {
      email: payload.sub,
      role: payload.role || payload.roles || null,
      exp: new Date(payload.exp * 1000),
    }
  } catch {
    return null
  }
}

export { tokenManager }

