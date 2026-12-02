
import {
  createContext,
  useContext,
  useEffect,
  useState,
} from 'react'

import {
  loginUser,
  registerUser,
  getCurrentUser,
  logoutUser,
} from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [authLoading, setAuthLoading] = useState(true)

  useEffect(() => {
    let active = true

    const restoreSession = async () => {
      const token = localStorage.getItem('access_token')

      if (!token) {
        setAuthLoading(false)
        return
      }

      try {
        const currentUser = await getCurrentUser()

        if (active) setUser(currentUser)
      } catch (error) {
        logoutUser()
        if (active) setUser(null)
      } finally {
        if (active) setAuthLoading(false)
      }
    }

    restoreSession()

    return () => {
      active = false
    }
  }, [])

  const login = async (email, password) => {
    const result = await loginUser(email, password)
    setUser(result.user)
    return result
  }

  const register = async (username, email, password) => {
    const result = await registerUser(username, email, password)
    setUser(result.user)
    return result
  }

  const logout = () => {
    logoutUser()
    setUser(null)
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        authenticated: Boolean(user),
        authLoading,
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)

  if (!context) {
    throw new Error('useAuth must be used inside AuthProvider')
  }

  return context
}
