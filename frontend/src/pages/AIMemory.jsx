
import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Brain,
  Search,
  Plus,
  RefreshCw,
  Trash2,
  X,
  Target,
  BookOpen,
  Heart,
  Lightbulb,
  FolderOpen,
  AlertCircle,
  CheckCircle2,
  Clock,
} from "lucide-react";
import "./AIMemory.css";

const API_BASE =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

const CATEGORIES = [
  "goals",
  "preferences",
  "completed_topics",
  "weak_topics",
  "other",
];

const CATEGORY_ICONS = {
  goals: Target,
  preferences: Heart,
  completed_topics: BookOpen,
  weak_topics: Lightbulb,
  other: FolderOpen,
};

function getToken() {
  return localStorage.getItem("access_token");
}

async function memoryRequest(path, options = {}) {
  const token = getToken();

  if (!token) {
    throw new Error("Your session has expired. Please log in again.");
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/json",
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers,
    },
  });

  const result = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      result.detail || result.message || "The memory request failed."
    );
  }

  return result;
}

function formatDate(value) {
  if (!value) return "Date unavailable";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) return "Date unavailable";

  return date.toLocaleDateString(undefined, {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

function categoryLabel(category) {
  return String(category || "other")
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

export default function AIMemory() {
  const [memories, setMemories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [search, setSearch] = useState("");
  const [activeCategory, setActiveCategory] = useState("all");
  const [showForm, setShowForm] = useState(false);
  const [saving, setSaving] = useState(false);
  const [deletingId, setDeletingId] = useState(null);
  const [form, setForm] = useState({
    category: "goals",
    information: "",
  });

  const loadMemories = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const result = await memoryRequest("/memory/list");
      setMemories(Array.isArray(result.memories) ? result.memories : []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadMemories();
  }, [loadMemories]);

  const filteredMemories = useMemo(() => {
    const term = search.trim().toLowerCase();

    return memories.filter((memory) => {
      const matchesCategory =
        activeCategory === "all" || memory.category === activeCategory;

      const matchesSearch =
        !term ||
        memory.information?.toLowerCase().includes(term) ||
        memory.category?.toLowerCase().includes(term);

      return matchesCategory && matchesSearch;
    });
  }, [memories, search, activeCategory]);

  const categoryCounts = useMemo(() => {
    return memories.reduce((counts, memory) => {
      counts[memory.category] = (counts[memory.category] || 0) + 1;
      return counts;
    }, {});
  }, [memories]);

  async function handleSave(event) {
    event.preventDefault();

    if (!form.information.trim()) {
      setError("Please enter information to save.");
      return;
    }

    setSaving(true);
    setError("");
    setSuccess("");

    try {
      const result = await memoryRequest("/memory/save", {
        method: "POST",
        body: JSON.stringify({
          category: form.category,
          information: form.information.trim(),
        }),
      });

      setSuccess(result.result || "Memory saved successfully.");
      setForm({ category: "goals", information: "" });
      setShowForm(false);
      await loadMemories();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete(memoryId) {
    const confirmed = window.confirm(
      "Delete this memory permanently? This action cannot be undone."
    );

    if (!confirmed) return;

    setDeletingId(memoryId);
    setError("");
    setSuccess("");

    try {
      const result = await memoryRequest(`/memory/${memoryId}`, {
        method: "DELETE",
      });

      setMemories((current) =>
        current.filter((memory) => memory.id !== memoryId)
      );
      setSuccess(result.result || "Memory deleted successfully.");
    } catch (err) {
      setError(err.message);
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <main className="memory-page">
      <header className="memory-header">
        <div>
          <div className="memory-eyebrow">
            <Brain size={15} /> PERSONAL KNOWLEDGE CENTER
          </div>
          <h1>AI Memory</h1>
          <p>
            Your Study Buddy's saved knowledge, learning goals, preferences,
            and progress.
          </p>
        </div>

        <div className="memory-header-actions">
          <button
            className="memory-refresh-btn"
            onClick={loadMemories}
            disabled={loading}
          >
            <RefreshCw size={16} />
            Refresh
          </button>

          <button
            className="memory-add-btn"
            onClick={() => {
              setError("");
              setSuccess("");
              setShowForm(true);
            }}
          >
            <Plus size={17} />
            Add memory
          </button>
        </div>
      </header>

      {error && (
        <div className="memory-alert memory-alert-error">
          <AlertCircle size={17} />
          <span>{error}</span>
          <button onClick={() => setError("")} aria-label="Dismiss error">
            <X size={16} />
          </button>
        </div>
      )}

      {success && (
        <div className="memory-alert memory-alert-success">
          <CheckCircle2 size={17} />
          <span>{success}</span>
          <button
            onClick={() => setSuccess("")}
            aria-label="Dismiss message"
          >
            <X size={16} />
          </button>
        </div>
      )}

      <section className="memory-overview">
        <div className="memory-overview-card memory-overview-primary">
          <div className="memory-overview-icon">
            <Brain size={22} />
          </div>
          <div>
            <span>Total saved memories</span>
            <strong>{memories.length}</strong>
            <small>Personal learning records</small>
          </div>
        </div>

        <div className="memory-overview-card">
          <div className="memory-overview-icon memory-icon-blue">
            <Target size={22} />
          </div>
          <div>
            <span>Goals</span>
            <strong>{categoryCounts.goals || 0}</strong>
            <small>Your learning objectives</small>
          </div>
        </div>

        <div className="memory-overview-card">
          <div className="memory-overview-icon memory-icon-green">
            <BookOpen size={22} />
          </div>
          <div>
            <span>Completed topics</span>
            <strong>{categoryCounts.completed_topics || 0}</strong>
            <small>Topics you've covered</small>
          </div>
        </div>

        <div className="memory-overview-card">
          <div className="memory-overview-icon memory-icon-orange">
            <Lightbulb size={22} />
          </div>
          <div>
            <span>Weak topics</span>
            <strong>{categoryCounts.weak_topics || 0}</strong>
            <small>Areas to practice more</small>
          </div>
        </div>
      </section>

      {showForm && (
        <div className="memory-modal-backdrop">
          <form className="memory-form" onSubmit={handleSave}>
            <div className="memory-form-heading">
              <div>
                <span className="memory-eyebrow">PERSONAL KNOWLEDGE</span>
                <h2>Add a memory</h2>
              </div>
              <button
                type="button"
                className="memory-close-btn"
                onClick={() => setShowForm(false)}
                aria-label="Close form"
              >
                <X size={19} />
              </button>
            </div>

            <label htmlFor="memory-category">Category</label>
            <select
              id="memory-category"
              value={form.category}
              onChange={(event) =>
                setForm((current) => ({
                  ...current,
                  category: event.target.value,
                }))
              }
            >
              {CATEGORIES.map((category) => (
                <option key={category} value={category}>
                  {categoryLabel(category)}
                </option>
              ))}
            </select>

            <label htmlFor="memory-information">What should Study Buddy remember?</label>
            <textarea
              id="memory-information"
              value={form.information}
              onChange={(event) =>
                setForm((current) => ({
                  ...current,
                  information: event.target.value,
                }))
              }
              placeholder="Example: My goal is to prepare for Java developer placements."
              maxLength={2000}
              rows={5}
              required
            />

            <div className="memory-character-count">
              {form.information.length}/2000 characters
            </div>

            <div className="memory-form-actions">
              <button
                type="button"
                className="memory-cancel-btn"
                onClick={() => setShowForm(false)}
              >
                Cancel
              </button>
              <button
                type="submit"
                className="memory-add-btn"
                disabled={saving}
              >
                {saving ? "Saving..." : "Save memory"}
              </button>
            </div>
          </form>
        </div>
      )}

      <section className="memory-library">
        <div className="memory-library-heading">
          <div>
            <h2>Memory library</h2>
            <p>Browse and manage your saved information.</p>
          </div>
          <span className="memory-result-count">
            {filteredMemories.length} records
          </span>
        </div>

        <div className="memory-toolbar">
          <div className="memory-search">
            <Search size={18} />
            <input
              type="search"
              placeholder="Search your memories..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
            {search && (
              <button
                onClick={() => setSearch("")}
                aria-label="Clear search"
              >
                <X size={15} />
              </button>
            )}
          </div>
        </div>

        <div className="memory-category-filters">
          <button
            className={activeCategory === "all" ? "active" : ""}
            onClick={() => setActiveCategory("all")}
          >
            All memories
            <span>{memories.length}</span>
          </button>

          {CATEGORIES.map((category) => {
            const Icon = CATEGORY_ICONS[category];

            return (
              <button
                key={category}
                className={activeCategory === category ? "active" : ""}
                onClick={() => setActiveCategory(category)}
              >
                <Icon size={14} />
                {categoryLabel(category)}
                <span>{categoryCounts[category] || 0}</span>
              </button>
            );
          })}
        </div>

        {loading ? (
          <div className="memory-empty-state">
            <div className="memory-spinner" />
            <h3>Loading your memories</h3>
            <p>Retrieving your personal learning records...</p>
          </div>
        ) : error && memories.length === 0 ? (
          <div className="memory-empty-state">
            <AlertCircle size={34} />
            <h3>Couldn't load memories</h3>
            <p>Check your connection and try again.</p>
            <button className="memory-add-btn" onClick={loadMemories}>
              Retry
            </button>
          </div>
        ) : filteredMemories.length === 0 ? (
          <div className="memory-empty-state">
            <FolderOpen size={38} />
            <h3>
              {memories.length === 0
                ? "Your memory library is empty"
                : "No matching memories"}
            </h3>
            <p>
              {memories.length === 0
                ? "Save your first learning goal, preference, or topic."
                : "Try another search or category filter."}
            </p>
            {memories.length === 0 && (
              <button
                className="memory-add-btn"
                onClick={() => setShowForm(true)}
              >
                <Plus size={16} /> Add your first memory
              </button>
            )}
          </div>
        ) : (
          <div className="memory-cards-grid">
            {filteredMemories.map((memory) => {
              const Icon =
                CATEGORY_ICONS[memory.category] || FolderOpen;

              return (
                <article className="memory-card" key={memory.id}>
                  <div className="memory-card-top">
                    <div className="memory-card-category">
                      <span className="memory-card-icon">
                        <Icon size={17} />
                      </span>
                      <span>{categoryLabel(memory.category)}</span>
                    </div>

                    <button
                      className="memory-delete-btn"
                      onClick={() => handleDelete(memory.id)}
                      disabled={deletingId === memory.id}
                      aria-label="Delete memory"
                      title="Delete memory"
                    >
                      {deletingId === memory.id ? (
                        <RefreshCw size={16} className="memory-spin-icon" />
                      ) : (
                        <Trash2 size={16} />
                      )}
                    </button>
                  </div>

                  <p className="memory-card-information">
                    {memory.information}
                  </p>

                  <div className="memory-card-footer">
                    <span>
                      <Clock size={13} />
                      {formatDate(memory.created_at)}
                    </span>
                    <span className="memory-record-id">
                      ID #{memory.id}
                    </span>
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>

      <footer className="memory-privacy-note">
        <Brain size={17} />
        <p>
          Your memories are retrieved and managed within your authenticated
          account. Only your own saved records are shown here.
        </p>
      </footer>
    </main>
  );
}
