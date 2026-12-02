
import { useState } from 'react'
import {
  Bell,
  Menu,
  Settings,
  Clock,
  Trophy,
  TrendingUp,
  Volume2,
  Check,
  ChevronRight,
  X,
  LogOut,
} from 'lucide-react'

export default function Topbar({
  onMenuClick,
  onProfileClick,
  onLogout,
  profileInitial = 'S',
  settings,
  onUpdateNotificationPreference,
  onOpenSettings,
  themeLoading = false,
}) {
  const [notificationsOpen, setNotificationsOpen] = useState(false)

  const notificationOptions = [
    {
      key: 'dailyReminders',
      label: 'Daily study reminders',
      description: 'Reminders to keep your study routine on track.',
      icon: Clock,
    },
    {
      key: 'quizNotifications',
      label: 'Quiz notifications',
      description: 'Updates when quiz activities are completed.',
      icon: Trophy,
    },
    {
      key: 'progressNotifications',
      label: 'Progress updates',
      description: 'Updates about your learning progress.',
      icon: TrendingUp,
    },
    {
      key: 'soundEffects',
      label: 'Sound effects',
      description: 'Play sounds for supported interactions.',
      icon: Volume2,
    },
  ]

  return (
    <header className="topbar">
      <div className="topbar-left">
        <button
          className="mobile-menu"
          onClick={onMenuClick}
          aria-label="Open navigation"
        >
          <Menu size={20} />
        </button>

        <div className="breadcrumb">
          <span>Workspace</span>
          <span className="breadcrumb-divider">/</span>
          <strong>AI Assistant</strong>
        </div>
      </div>

      <div className="topbar-right">
        <div className="system-status">
          <span className="status-dot" />
          <span>Agent Online</span>
        </div>

        <div className="notification-wrapper">
          <button
            type="button"
            className={`icon-button notification-button ${
              notificationsOpen ? 'notification-active' : ''
            }`}
            aria-label="Open notification preferences"
            aria-expanded={notificationsOpen}
            title="Notification preferences"
            onClick={() => setNotificationsOpen((open) => !open)}
          >
            <Bell size={19} />
            <span className="notification-indicator" />
          </button>

          {notificationsOpen && (
            <>
              <button
                className="notification-dismiss-layer"
                aria-label="Close notification panel"
                onClick={() => setNotificationsOpen(false)}
              />

              <section className="notification-panel">
                <div className="notification-panel-header">
                  <div>
                    <span className="notification-eyebrow">
                      PERSONALIZATION
                    </span>
                    <h3>Notifications</h3>
                    <p>Manage your learning updates.</p>
                  </div>

                  <button
                    type="button"
                    className="notification-close"
                    onClick={() => setNotificationsOpen(false)}
                    aria-label="Close notifications"
                  >
                    <X size={17} />
                  </button>
                </div>

                <div className="notification-panel-status">
                  <span className="notification-status-icon">
                    <Check size={15} />
                  </span>
                  <div>
                    <strong>Your preferences</strong>
                    <span>
                      {notificationOptions.filter(
                        (option) => settings?.[option.key] === true
                      ).length} of {notificationOptions.length} options enabled
                    </span>
                  </div>
                </div>

                <div className="notification-options">
                  {notificationOptions.map((option) => {
                    const Icon = option.icon
                    const enabled = Boolean(settings?.[option.key])

                    return (
                      <div
                        className="notification-option"
                        key={option.key}
                      >
                        <div className="notification-option-icon">
                          <Icon size={17} />
                        </div>

                        <div className="notification-option-copy">
                          <strong>{option.label}</strong>
                          <span>{option.description}</span>
                        </div>

                        <button
                          type="button"
                          role="switch"
                          aria-checked={enabled}
                          aria-label={`${option.label}: ${enabled ? 'enabled' : 'disabled'}`}
                          className={`notification-switch ${
                            enabled ? 'active' : ''
                          }`}
                          disabled={!settings || themeLoading}
                          onClick={() =>
                            onUpdateNotificationPreference(
                              option.key,
                              !enabled
                            )
                          }
                        >
                          <span />
                        </button>
                      </div>
                    )
                  })}
                </div>

                <button
                  type="button"
                  className="notification-settings-link"
                  onClick={() => {
                    setNotificationsOpen(false)
                    onOpenSettings()
                  }}
                >
                  <Settings size={16} />
                  Manage all settings
                  <ChevronRight size={16} />
                </button>
              </section>
            </>
          )}
        </div>

        <button
  type="button"
  className="topbar-logout-button"
  onClick={onLogout}
  title="Sign out"
  aria-label="Sign out"
>
  <LogOut size={19} />
  <span>Sign out</span>
</button>

        <button
          type="button"
          className="topbar-avatar"
          onClick={onProfileClick}
          aria-label="Open student profile"
          title="My Profile"
        >
          {profileInitial}
        </button>
      </div>
    </header>
  )
}
