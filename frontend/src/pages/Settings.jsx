
import { useEffect, useState } from "react";

import {
  Settings as SettingsIcon,
  User,
  BookOpen,
  Bell,
  Shield,
  Save,
  RotateCcw,
  Check,
  LoaderCircle,
  Cloud,
} from "lucide-react";

import {
  getSettings,
  updateSettings,
  resetSettings as resetSettingsAPI,
} from "../services/api";

import "./Settings.css";

const DEFAULT_SETTINGS = {
  language: "English",
  defaultSubject: "Python",
  studyGoal: 2,
  difficulty: "Intermediate",
  dailyReminders: true,
  quizNotifications: true,
  progressNotifications: true,
  soundEffects: false,
};

export default function Settings() {
  const [settings, setSettings] = useState(DEFAULT_SETTINGS);
  const [saved, setSaved] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [activeSection, setActiveSection] = useState("general");
  const [updatedAt, setUpdatedAt] = useState(null);

  // Load settings from the authenticated backend.
  useEffect(() => {
    let active = true;

    async function loadPreferences() {
      try {
        setLoading(true);
        setError("");

        const data = await getSettings();

        if (!active) return;

        setSettings({
          ...DEFAULT_SETTINGS,
          ...data.settings,
        });

        setUpdatedAt(data.updated_at);
      } catch (err) {
        if (!active) return;

        setError(
          err.response?.data?.detail ||
            "Unable to load preferences. Please try again."
        );
      } finally {
        if (active) setLoading(false);
      }
    }

    loadPreferences();

    return () => {
      active = false;
    };
  }, []);

  // Update an individual preference.
  const updateSetting = (key, value) => {
    setSettings((previous) => ({
      ...previous,
      [key]: value,
    }));

    setSaved(false);
    setError("");
  };

  // Save preferences to SQLite through FastAPI.
  const saveSettings = async () => {
    try {
      setSaving(true);
      setSaved(false);
      setError("");

      const data = await updateSettings(settings);

      setSettings({
        ...DEFAULT_SETTINGS,
        ...data.settings,
      });

      setUpdatedAt(data.updated_at);


      setSaved(true);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to save preferences. Please try again."
      );
    } finally {
      setSaving(false);
    }
  };

  // Reset preferences using the backend.
  const resetSettings = async () => {
    const confirmed = window.confirm(
      "Are you sure you want to reset all preferences?"
    );

    if (!confirmed) return;

    try {
      setSaving(true);
      setSaved(false);
      setError("");

      const data = await resetSettingsAPI();

      setSettings({
        ...DEFAULT_SETTINGS,
        ...data.settings,
      });

      setUpdatedAt(data.updated_at);


      setSaved(true);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to reset preferences."
      );
    } finally {
      setSaving(false);
    }
  };

  const sections = [
    { id: "general", label: "General", icon: SettingsIcon },
    { id: "study", label: "Study Preferences", icon: BookOpen },
    { id: "notifications", label: "Notifications", icon: Bell },
    { id: "privacy", label: "Privacy & Security", icon: Shield },
  ];

  const Toggle = ({ label, description, checked, onChange }) => (
    <div className="settings-toggle-row">
      <div>
        <h4>{label}</h4>
        <p>{description}</p>
      </div>

      <button
        type="button"
        className={`settings-switch ${checked ? "active" : ""}`}
        onClick={() => onChange(!checked)}
        role="switch"
        aria-checked={checked}
        aria-label={label}
      >
        <span />
      </button>
    </div>
  );

  const SaveButton = ({ footer = false }) => (
    <button
      type="button"
      className={footer ? "" : "settings-save-btn"}
      onClick={saveSettings}
      disabled={loading || saving}
    >
      {saving ? (
        <LoaderCircle size={17} className="settings-spinner" />
      ) : saved ? (
        <Check size={17} />
      ) : (
        <Save size={17} />
      )}

      {saving
        ? "Saving..."
        : saved
          ? "Saved"
          : footer
            ? "Save Preferences"
            : "Save Changes"}
    </button>
  );

  return (
    <main className="settings-page">
      {loading && (
        <div className="settings-status loading">
          <LoaderCircle size={17} className="settings-spinner" />
          Loading your saved preferences...
        </div>
      )}

      {error && (
        <div className="settings-status error" role="alert">
          <span>{error}</span>
          <button onClick={() => window.location.reload()}>
            Retry
          </button>
        </div>
      )}

      {saved && (
        <div className="settings-status success" role="status">
          <Check size={17} />
          Your preferences have been saved to your account.
        </div>
      )}

      <header className="settings-header">
        <div>
          <div className="settings-eyebrow">
            <SettingsIcon size={15} />
            PERSONALIZATION
          </div>

          <h1>Settings</h1>

          <p>
            Customize your learning environment and study experience.
          </p>
        </div>

        <SaveButton />
      </header>

      <div className="settings-layout">
        <aside className="settings-sidebar">
          <div className="settings-sidebar-title">
            PREFERENCES
          </div>

          {sections.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              className={`settings-nav-item ${
                activeSection === id ? "selected" : ""
              }`}
              onClick={() => setActiveSection(id)}
            >
              <Icon size={18} />
              <span>{label}</span>
            </button>
          ))}

          <div className="settings-sidebar-bottom">
            <button
              className="settings-reset-btn"
              onClick={resetSettings}
              disabled={loading || saving}
            >
              <RotateCcw size={16} />
              Reset preferences
            </button>
          </div>
        </aside>

        <section className="settings-content">
          {activeSection === "general" && (
            <div className="settings-section">
              <div className="settings-section-heading">
                <User size={20} />

                <div>
                  <h2>General Settings</h2>
                  <p>Manage your basic application preferences.</p>
                </div>
              </div>

              <div className="settings-card">
                <label className="settings-field">
                  <span>Display language</span>

                  <select
                    value={settings.language}
                    onChange={(e) =>
                      updateSetting("language", e.target.value)
                    }
                    disabled={loading}
                  >
                    <option value="English">English</option>
                  </select>

                  <small>
                    Additional language options can be added later.
                  </small>
                </label>

                <div className="settings-divider" />

                <label className="settings-field">
                  <span>Default learning subject</span>

                  <select
                    value={settings.defaultSubject}
                    onChange={(e) =>
                      updateSetting("defaultSubject", e.target.value)
                    }
                    disabled={loading}
                  >
                    <option>Python</option>
                    <option>Java</option>
                    <option>SQL</option>
                    <option>Data Structures</option>
                    <option>Machine Learning</option>
                  </select>
                </label>
              </div>
            </div>
          )}


          {activeSection === "study" && (
            <div className="settings-section">
              <div className="settings-section-heading">
                <BookOpen size={20} />

                <div>
                  <h2>Study Preferences</h2>
                  <p>Configure your personal learning targets.</p>
                </div>
              </div>

              <div className="settings-card">
                <label className="settings-field">
                  <span>Daily study goal</span>

                  <select
                    value={settings.studyGoal}
                    onChange={(e) =>
                      updateSetting("studyGoal", Number(e.target.value))
                    }
                  >
                    {[1, 2, 3, 4, 5, 6].map((hours) => (
                      <option key={hours} value={hours}>
                        {hours} {hours === 1 ? "hour" : "hours"} per day
                      </option>
                    ))}
                  </select>
                </label>

                <div className="settings-divider" />

                <label className="settings-field">
                  <span>Preferred question difficulty</span>

                  <select
                    value={settings.difficulty}
                    onChange={(e) =>
                      updateSetting("difficulty", e.target.value)
                    }
                  >
                    <option>Beginner</option>
                    <option>Intermediate</option>
                    <option>Advanced</option>
                  </select>
                </label>
              </div>
            </div>
          )}

          {activeSection === "notifications" && (
            <div className="settings-section">
              <div className="settings-section-heading">
                <Bell size={20} />

                <div>
                  <h2>Notifications</h2>
                  <p>Choose which study notifications you want enabled.</p>
                </div>
              </div>

              <div className="settings-card">
                <Toggle
                  label="Daily study reminders"
                  description="Enable reminders for your daily learning goal."
                  checked={settings.dailyReminders}
                  onChange={(v) => updateSetting("dailyReminders", v)}
                />

                <div className="settings-divider" />

                <Toggle
                  label="Quiz notifications"
                  description="Show notifications related to quiz activity."
                  checked={settings.quizNotifications}
                  onChange={(v) => updateSetting("quizNotifications", v)}
                />

                <div className="settings-divider" />

                <Toggle
                  label="Learning progress updates"
                  description="Keep track of learning milestones and progress."
                  checked={settings.progressNotifications}
                  onChange={(v) =>
                    updateSetting("progressNotifications", v)
                  }
                />

                <div className="settings-divider" />

                <Toggle
                  label="Sound effects"
                  description="Enable sound effects where supported."
                  checked={settings.soundEffects}
                  onChange={(v) => updateSetting("soundEffects", v)}
                />
              </div>
            </div>
          )}

          {activeSection === "privacy" && (
            <div className="settings-section">
              <div className="settings-section-heading">
                <Shield size={20} />

                <div>
                  <h2>Privacy & Security</h2>
                  <p>
                    Understand how your preferences and learning data are handled.
                  </p>
                </div>
              </div>

              <div className="settings-card">
                <div className="privacy-info">
                  <Cloud size={22} />

                  <div>
                    <h3>Cloud-synchronized preferences</h3>

                    <p>
                      Your preferences are associated with your authenticated
                      account and stored in the application database.
                      They can be retrieved when you sign in from another device.
                    </p>
                  </div>
                </div>

                <div className="settings-divider" />

                <div className="privacy-info">
                  <User size={22} />

                  <div>
                    <h3>Account security</h3>

                    <p>
                      Your account authentication is handled by the existing
                      login system. Your password and authentication credentials
                      are not modified by this settings page.
                    </p>
                  </div>
                </div>

                {updatedAt && (
                  <>
                    <div className="settings-divider" />

                    <div className="privacy-info">
                      <Check size={22} />

                      <div>
                        <h3>Last synchronized</h3>
                        <p>
                          {new Date(updatedAt).toLocaleString()}
                        </p>
                      </div>
                    </div>
                  </>
                )}
              </div>
            </div>
          )}

          <div className="settings-footer">
            <span>
              Changes are synchronized with your account when saved.
            </span>

            <SaveButton footer />
          </div>
        </section>
      </div>
    </main>
  );
}
