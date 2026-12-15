// Contexto de autenticación: maneja login, token, usuario actual y logout
import { createContext, useContext, useEffect, useState } from 'react'
import { api, clearToken, getToken, setToken } from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = getToken()
    if (!token) { setLoading(false); return }
    api('/me')
      .then(setUser)
      .catch(() => { clearToken(); setUser(null) })
      .finally(() => setLoading(false))
  }, [])

  async function login(email, password) {
    // /login espera form-urlencoded con campos username y password
    const data = await api('/login', {
      method: 'POST',
      form: true,
      auth: false,
      body: { username: email, password },
    })
    setToken(data.access_token)
    const me = await api('/me')
    setUser(me)
    return me
  }

  function logout() {
    clearToken()
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
