
import { useState, useEffect, useCallback } from 'react'
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
  useNavigate,
} from 'react-router-dom'
import { AnimatePresence, motion } from 'framer-motion'
import {
  Menu,
  X,
  LogOut,
  PanelRightClose,
  PanelRightOpen,
} from 'lucide-react'

import Sidebar from './components/Sidebar'
import Topbar from './components/Topbar'
import ChatHistory from './components/ChatHistory'

import Chat from './pages/Chat'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import StudyPlanner from './pages/StudyPlanner'
import QuizArena from './pages/QuizArena'
import Analytics from './pages/Analytics'
import AIMemory from './pages/AIMemory'
import Settings from './pages/Settings'
import HelpSupport from './pages/HelpSupport'

import { AuthProvider, useAuth } from './context/AuthContext'
import { getSettings, updateSettings } from './services/api'

import './App.css'


// ==========================================
// PROTECTED ROUTE
// ==========================================

function ProtectedRoute({ children }) {
  const { authenticated, authLoading } = useAuth()

  if (authLoading) {
    return (
      <div className="auth-loading">
        Restoring your session...
      </div>
    )
  }

  return authenticated
    ? children
    : <Navigate to="/login" replace />
}


// ==========================================
// MAIN APPLICATION SHELL
// ==========================================

function AppShell() {
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const [historyOpen, setHistoryOpen] = useState(true)

  const [activeConversation, setActiveConversation] = useState(null)

  // Shared profile state for both profile icons
  const [profileOpen, setProfileOpen] = useState(false)

  // Application theme state
  const [currentSettings, setCurrentSettings] = useState(null)
  const [themeLoading, setThemeLoading] = useState(false)

  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const username =
    user?.username || user?.email || 'Student'

  const profileInitial = username
    .charAt(0)
    .toUpperCase()


  // ========================================
  // LOAD SAVED SETTINGS FROM BACKEND
  // ========================================

 useEffect(() => {
  document.documentElement.dataset.theme = 'dark'

  let active = true

  async function loadAppSettings() {
    try {
      const response = await getSettings()

      if (active) {
        setCurrentSettings(response.settings)
      }
    } catch (error) {
      console.error('Unable to load application settings:', error)
    }
  }

  loadAppSettings()

  return () => {
    active = false
  }
}, [])

const handleNotificationPreferenceChange = async (key, value) => {
  if (!currentSettings || themeLoading) return

  const previousSettings = currentSettings

  const updatedSettings = {
    ...currentSettings,
    [key]: value,
  }

  setCurrentSettings(updatedSettings)

  try {
    setThemeLoading(true)

    const response = await updateSettings(updatedSettings)

    setCurrentSettings(
      response.settings || updatedSettings
    )

  } catch (error) {
    console.error('Notification preference update failed:', error)

    setCurrentSettings(previousSettings)

  } finally {
    setThemeLoading(false)
  }
}

  // ========================================
  // APPLY AND SAVE THEME
  // ========================================

 const handleThemeToggle = async () => {
  if (themeLoading || !currentSettings) return

  const previousSettings = currentSettings
  const nextTheme = darkMode ? 'light' : 'dark'

  const updatedSettings = {
    ...currentSettings,
    theme: nextTheme,
  }

  setDarkMode(nextTheme === 'dark')
  document.documentElement.dataset.theme = nextTheme

  try {
    setThemeLoading(true)

    const response = await updateSettings(updatedSettings)

    const savedSettings = response.settings || updatedSettings

    setCurrentSettings(savedSettings)

    const savedTheme = savedSettings.theme === 'dark'

    setDarkMode(savedTheme)
    document.documentElement.dataset.theme =
      savedTheme ? 'dark' : 'light'

  } catch (error) {
    console.error('Theme update failed:', error)

    setCurrentSettings(previousSettings)

    setDarkMode(previousSettings.theme === 'dark')

    document.documentElement.dataset.theme =
      previousSettings.theme

  } finally {
    setThemeLoading(false)
  }
}

  // ========================================
  // PROFILE MODAL
  // ========================================

  const handleProfileClick = () => {
    setProfileOpen(true)
  }


  // ========================================
  // CHAT CONVERSATION EVENTS
  // ========================================

  useEffect(() => {
    const handleActiveConversation = (event) => {
      setActiveConversation(event.detail)
    }

    window.addEventListener(
      'studybuddy:conversation-active',
      handleActiveConversation
    )

    return () => {
      window.removeEventListener(
        'studybuddy:conversation-active',
        handleActiveConversation
      )
    }
  }, [])


  // ========================================
  // CLOSE PROFILE WITH ESCAPE
  // ========================================

  useEffect(() => {
    const handleEscape = (event) => {
      if (event.key === 'Escape') {
        setProfileOpen(false)
      }
    }

    document.addEventListener('keydown', handleEscape)

    return () => {
      document.removeEventListener('keydown', handleEscape)
    }
  }, [])


  // ========================================
  // APPLICATION UI
  // ========================================

  return (
    <div className="app-shell">

      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />

      <div className="app-frame">

        {/* Mobile overlay */}

        <AnimatePresence>
          {mobileOpen && (
            <motion.div
              className="mobile-overlay"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setMobileOpen(false)}
            />
          )}
        </AnimatePresence>


        {/* Sidebar */}

        <div
          className={`sidebar-container ${
            mobileOpen ? 'mobile-open' : ''
          }`}
        >
          <Sidebar
            collapsed={collapsed}
            setCollapsed={setCollapsed}
            profileOpen={profileOpen}
            setProfileOpen={setProfileOpen}
          />

          <button
            className="mobile-close"
            onClick={() => setMobileOpen(false)}
            aria-label="Close navigation"
          >
            <X size={18} />
          </button>
        </div>


        {/* Main application column */}

        <section className="main-column">

          {/* Topbar */}

          <Topbar
  onMenuClick={() => setMobileOpen(true)}
  onProfileClick={() => setProfileOpen(true)}
  onLogout={logout}
  profileInitial={profileInitial}
  settings={currentSettings}
  onUpdateNotificationPreference={handleNotificationPreferenceChange}
  onOpenSettings={() => navigate('/settings')}
  themeLoading={themeLoading}
/>


          <div className="content-layout">

            <div className="page-content">



              {/* Scrollable workspace */}

              <div className="workspace-scroll">

                <Routes>
                  <Route
                    path="/"
                    element={<Dashboard />}
                  />

                  <Route
                    path="/chat"
                    element={<Chat />}
                  />

                  <Route
                    path="/planner"
                    element={<StudyPlanner />}
                  />

                  <Route
                    path="/quiz"
                    element={<QuizArena />}
                  />

                  <Route
                    path="/analytics"
                    element={<Analytics />}
                  />

                  <Route
                    path="/memory"
                    element={<AIMemory />}
                  />

                  <Route
                    path="/settings"
                    element={<Settings />}
                  />

                  <Route
                    path="/help"
                    element={<HelpSupport />}
                  />

                  <Route
                    path="*"
                    element={<Navigate to="/" replace />}
                  />
                </Routes>

              </div>

            </div>


            {/* Conversation history */}

            <AnimatePresence initial={false}>
              {historyOpen && (
                <motion.div
                  className="history-container"
                  initial={{
                    opacity: 0,
                    width: 0,
                  }}
                  animate={{
                    opacity: 1,
                    width: 270,
                  }}
                  exit={{
                    opacity: 0,
                    width: 0,
                  }}
                  transition={{
                    duration: 0.25,
                  }}
                >
<ChatHistory
  activeConversation={activeConversation}

  onNewChat={() => {
    setActiveConversation(null)

    window.dispatchEvent(
      new CustomEvent('studybuddy:new-chat')
    )
  }}

  onSelectConversation={(conversation) => {
    setActiveConversation(conversation.id)

    window.dispatchEvent(
      new CustomEvent('studybuddy:open-chat', {
        detail: conversation.id,
      })
    )
  }}

  onToggleHistory={() => setHistoryOpen(false)}
/>

                </motion.div>
              )}
            </AnimatePresence>

          </div>

        </section>

      </div>


      {/* History toggle */}

<button
  className={`history-toggle ${historyOpen ? 'history-is-open' : 'history-is-closed'}`}
  onClick={() => setHistoryOpen((previous) => !previous)}
  title={historyOpen ? 'Close history panel' : 'Open history panel'}
  aria-label={historyOpen ? 'Close history panel' : 'Open history panel'}
>
  {historyOpen ? (
    <PanelRightClose size={19} />
  ) : (
    <PanelRightOpen size={19} />
  )}
</button>

    </div>
  )
}


// ==========================================
// APPLICATION ROUTES
// ==========================================

function AppRoutes() {
  const { authenticated, authLoading } = useAuth()

  if (authLoading) {
    return (
      <div className="auth-loading">
        Restoring your session...
      </div>
    )
  }

  return (
    <Routes>

      <Route
        path="/login"
        element={
          authenticated
            ? <Navigate to="/" replace />
            : <Login />
        }
      />

      <Route
        path="/*"
        element={
          <ProtectedRoute>
            <AppShell />
          </ProtectedRoute>
        }
      />

    </Routes>
  )
}


// ==========================================
// ROOT APPLICATION
// ==========================================

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  )
}
