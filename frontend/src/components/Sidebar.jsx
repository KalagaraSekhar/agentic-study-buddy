
import { useEffect, useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import {
  LayoutDashboard,
  MessageCircle,
  CalendarDays,
  Brain,
  ChartNoAxesCombined,
  Settings,
  CircleHelp,
  ChevronLeft,
  GraduationCap,
  UserRound,
  Mail,
  Palette,
  BookOpen,
  Bell,
  ShieldCheck,
  Clock,
  X,
  Check,
  Moon,
  Sun,
  ExternalLink,
  LoaderCircle,
} from 'lucide-react'

import { useAuth } from '../context/AuthContext'
import { getSettings } from '../services/api'

const navigation = [
  { label: 'Dashboard', path: '/', icon: LayoutDashboard },
  { label: 'AI Chat', path: '/chat', icon: MessageCircle },
  { label: 'Study Planner', path: '/planner', icon: CalendarDays },
  { label: 'Quiz Arena', path: '/quiz', icon: Brain },
  { label: 'Analytics', path: '/analytics', icon: ChartNoAxesCombined },
  { label: 'AI Memory', path: '/memory', icon: GraduationCap },
]

const preferences = [
  { label: 'Settings', path: '/settings', icon: Settings },
  { label: 'Help & Support', path: '/help', icon: CircleHelp },
]

const preferenceLabels = {
  theme: 'Appearance',
  language: 'Display language',
  defaultSubject: 'Default learning subject',
  studyGoal: 'Daily study goal',
  difficulty: 'Quiz difficulty',
  dailyReminders: 'Daily study reminders',
  quizNotifications: 'Quiz notifications',
  progressNotifications: 'Progress notifications',
  soundEffects: 'Sound effects',
}

function NavigationLink({ item, collapsed }) {
  const Icon = item.icon

  return (
    <NavLink
      to={item.path}
      end={item.path === '/'}
      title={collapsed ? item.label : undefined}
      className={({ isActive }) =>
        `nav-item ${isActive ? 'nav-item-active' : ''}`
      }
    >
      <Icon size={19} strokeWidth={1.8} />
      {!collapsed && <span>{item.label}</span>}

      {item.label === 'AI Chat' && !collapsed && (
        <span className="nav-live-dot" />
      )}
    </NavLink>
  )
}

function PreferenceValue({ label, value }) {
  let displayValue = value

  if (typeof value === 'boolean') {
    displayValue = value ? 'Enabled' : 'Disabled'
  }

  if (label === 'theme') {
    displayValue = value === 'dark' ? 'Dark mode' : 'Light mode'
  }

  if (label === 'studyGoal') {
    displayValue = `${value} ${value === 1 ? 'hour' : 'hours'} per day`
  }

  return (
    <div className="profile-preference-row">
      <span>{preferenceLabels[label] || label}</span>
      <strong className={typeof value === 'boolean'
        ? value ? 'preference-enabled' : 'preference-disabled'
        : ''
      }>
        {displayValue}
      </strong>
    </div>
  )
}

function ProfileCenter({ user, onClose }) {
  const navigate = useNavigate()

  const [activeTab, setActiveTab] = useState('overview')
  const [settings, setSettings] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const username = user?.username || 'Student'
  const email = user?.email || 'Email unavailable'
  const initial = username.charAt(0).toUpperCase()

  useEffect(() => {
    let active = true

    async function loadPreferences() {
      try {
        setLoading(true)
        setError('')

        const response = await getSettings()

        if (active) {
          setSettings(response.settings)
        }
      } catch (err) {
        if (active) {
          setError(
            err.response?.data?.detail ||
            'Unable to retrieve your saved preferences.'
          )
        }
      } finally {
        if (active) setLoading(false)
      }
    }

    loadPreferences()

    return () => {
      active = false
    }
  }, [])

  const openSettings = () => {
    onClose()
    navigate('/settings')
  }

  const tabs = [
    { id: 'overview', label: 'Overview', icon: UserRound },
    { id: 'preferences', label: 'My Preferences', icon: Palette },
    { id: 'account', label: 'Account', icon: ShieldCheck },
  ]

  return (
    <div className="profile-center-overlay" onMouseDown={onClose}>
      <section
        className="profile-center"
        role="dialog"
        aria-modal="true"
        aria-labelledby="profile-center-title"
        onMouseDown={(event) => event.stopPropagation()}
      >
        <header className="profile-center-header">
          <div>
            <span className="profile-center-eyebrow">
              STUDENT WORKSPACE
            </span>
            <h2 id="profile-center-title">My Profile</h2>
            <p>Manage your account and learning preferences.</p>
          </div>

          <button
            className="profile-center-close"
            onClick={onClose}
            aria-label="Close profile"
          >
            <X size={19} />
          </button>
        </header>

        <div className="profile-center-user">
          <div className="profile-center-avatar">{initial}</div>

          <div className="profile-center-user-info">
            <h3>{username}</h3>
            <p>{email}</p>
            <span>
              <Check size={12} />
              Signed in
            </span>
          </div>
        </div>

        <nav className="profile-center-tabs">
          {tabs.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              className={`profile-center-tab ${
                activeTab === id ? 'active' : ''
              }`}
              onClick={() => setActiveTab(id)}
              aria-pressed={activeTab === id}
            >
              <Icon size={16} />
              {label}
            </button>
          ))}
        </nav>

        <div className="profile-center-body">
          {activeTab === 'overview' && (
            <div className="profile-tab-content">
              <div className="profile-info-card">
                <div className="profile-info-icon">
                  <UserRound size={19} />
                </div>
                <div>
                  <span>Username</span>
                  <strong>{username}</strong>
                </div>
              </div>

              <div className="profile-info-card">
                <div className="profile-info-icon">
                  <Mail size={19} />
                </div>
                <div>
                  <span>Email address</span>
                  <strong>{email}</strong>
                </div>
              </div>

              <div className="profile-info-card">
                <div className="profile-info-icon">
                  <BookOpen size={19} />
                </div>
                <div>
                  <span>Default learning subject</span>
                  <strong>
                    {settings?.defaultSubject || 'Loading...'}
                  </strong>
                </div>
              </div>

              <div className="profile-info-card">
                <div className="profile-info-icon">
                  <Clock size={19} />
                </div>
                <div>
                  <span>Daily study target</span>
                  <strong>
                    {settings
                      ? `${settings.studyGoal} hours per day`
                      : 'Loading...'}
                  </strong>
                </div>
              </div>

              <button
                className="profile-primary-action"
                onClick={() => setActiveTab('preferences')}
              >
                View my preferences
                <ExternalLink size={15} />
              </button>
            </div>
          )}

          {activeTab === 'preferences' && (
            <div className="profile-tab-content">
              <div className="profile-preference-group">
                <div className="profile-group-heading">
                  <Palette size={17} />
                  <h3>Appearance & General</h3>
                </div>

                {loading ? (
                  <div className="profile-loading">
                    <LoaderCircle size={17} />
                    Loading saved preferences...
                  </div>
                ) : (
                  <>
                    <PreferenceValue
                      label="theme"
                      value={settings?.theme}
                    />
                    <PreferenceValue
                      label="language"
                      value={settings?.language}
                    />
                  </>
                )}
              </div>

              <div className="profile-preference-group">
                <div className="profile-group-heading">
                  <BookOpen size={17} />
                  <h3>Learning Preferences</h3>
                </div>

                {!loading && settings && (
                  <>
                    <PreferenceValue
                      label="defaultSubject"
                      value={settings.defaultSubject}
                    />
                    <PreferenceValue
                      label="studyGoal"
                      value={settings.studyGoal}
                    />
                    <PreferenceValue
                      label="difficulty"
                      value={settings.difficulty}
                    />
                  </>
                )}
              </div>

              <div className="profile-preference-group">
                <div className="profile-group-heading">
                  <Bell size={17} />
                  <h3>Notifications & Sound</h3>
                </div>

                {!loading && settings && (
                  <>
                    <PreferenceValue
                      label="dailyReminders"
                      value={settings.dailyReminders}
                    />
                    <PreferenceValue
                      label="quizNotifications"
                      value={settings.quizNotifications}
                    />
                    <PreferenceValue
                      label="progressNotifications"
                      value={settings.progressNotifications}
                    />
                    <PreferenceValue
                      label="soundEffects"
                      value={settings.soundEffects}
                    />
                  </>
                )}
              </div>

              {error && (
                <div className="profile-error">
                  {error}
                  <button onClick={() => navigate('/settings')}>
                    Open Settings
                  </button>
                </div>
              )}

              <button
                className="profile-primary-action"
                onClick={openSettings}
              >
                Manage all preferences
                <ExternalLink size={15} />
              </button>
            </div>
          )}

          {activeTab === 'account' && (
            <div className="profile-tab-content">
              <div className="profile-preference-group">
                <div className="profile-group-heading">
                  <ShieldCheck size={17} />
                  <h3>Account Information</h3>
                </div>

                <PreferenceValue
                  label="Username"
                  value={username}
                />
                <PreferenceValue
                  label="Email"
                  value={email}
                />
                <PreferenceValue
                  label="Authentication"
                  value="Authenticated session"
                />
              </div>

              <div className="profile-security-note">
                <ShieldCheck size={20} />
                <div>
                  <strong>Account security</strong>
                  <p>
                    Your account is protected by the application's
                    existing authentication system.
                  </p>
                </div>
              </div>

              <button
                className="profile-primary-action"
                onClick={openSettings}
              >
                Open account settings
                <ExternalLink size={15} />
              </button>
            </div>
          )}
        </div>

        <footer className="profile-center-footer">
          <span>NVIDIA Agentic Study Buddy</span>
          <button onClick={onClose}>Close</button>
        </footer>
      </section>
    </div>
  )
}

export default function Sidebar({
  collapsed,
  setCollapsed,
  profileOpen,
  setProfileOpen,
}) {
  const { user } = useAuth()


  const username = user?.username || user?.email || 'Student'
  const initial = username.charAt(0).toUpperCase()
  
  useEffect(() => {
  function handleEscape(event) {
    if (event.key === 'Escape') {
      setProfileOpen(false)
    }
  }

  function handleOpenProfile() {
    setProfileOpen(true)
  }

  document.addEventListener('keydown', handleEscape)

  window.addEventListener(
    'studybuddy:open-profile',
    handleOpenProfile
  )

  return () => {
    document.removeEventListener('keydown', handleEscape)

    window.removeEventListener(
      'studybuddy:open-profile',
      handleOpenProfile
    )
  }
}, [])

  return (
    <aside className={`sidebar ${collapsed ? 'sidebar-collapsed' : ''}`}>
      <div className="sidebar-brand">
        <div className="brand-mark">
          <Brain size={22} />
        </div>

        {!collapsed && (
          <div className="brand-copy">
            <span>AGENTIC</span>
            <strong>STUDY BUDDY</strong>
          </div>
        )}
      </div>

      <div className="sidebar-label">
        {!collapsed && 'WORKSPACE'}
      </div>

      <nav className="sidebar-nav">
        {navigation.map((item) => (
          <NavigationLink
            key={item.path}
            item={item}
            collapsed={collapsed}
          />
        ))}
      </nav>

      <div className="sidebar-bottom">
        <div className="sidebar-label">
          {!collapsed && 'PREFERENCES'}
        </div>

        <nav className="sidebar-nav">
          {preferences.map((item) => (
            <NavigationLink
              key={item.path}
              item={item}
              collapsed={collapsed}
            />
          ))}
        </nav>

        <button
          className="collapse-button"
          onClick={() => setCollapsed(!collapsed)}
          aria-label="Toggle sidebar"
        >
          <ChevronLeft
            size={17}
            className={collapsed ? 'rotate-icon' : ''}
          />
          {!collapsed && <span>Collapse sidebar</span>}
        </button>

        <button
          type="button"
          className={`sidebar-profile ${profileOpen ? 'profile-open' : ''}`}
          onClick={() => setProfileOpen(true)}
          aria-label="Open student profile and preferences"
        >
          <div className="profile-avatar">{initial}</div>

          {!collapsed && (
            <div className="profile-details">
              <strong>{username}</strong>
              <span>Personal workspace</span>
            </div>
          )}
        </button>
      </div>

      {profileOpen && (
        <ProfileCenter
          user={user}
          onClose={() => setProfileOpen(false)}
        />
      )}
    </aside>
  )
}
