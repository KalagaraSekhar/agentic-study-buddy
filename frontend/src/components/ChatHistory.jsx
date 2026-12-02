
import { useState, useEffect, useCallback } from 'react'
import {
  MessageCircle,
  Plus,
  Search,
  PanelRightClose,
  Clock3,
  Pencil,
  Trash2,
  Check,
  X,
} from 'lucide-react'

import {
  getConversations,
  renameConversation,
  deleteConversation,
} from '../services/api'

// Group conversations by their last updated date.
function getDateGroup(dateString) {
  const date = new Date(dateString)
  const now = new Date()

  const today = new Date(
    now.getFullYear(),
    now.getMonth(),
    now.getDate()
  )

  const yesterday = new Date(today)
  yesterday.setDate(yesterday.getDate() - 1)

  if (date >= today) return 'Today'
  if (date >= yesterday) return 'Yesterday'

  const lastWeek = new Date(today)
  lastWeek.setDate(lastWeek.getDate() - 7)

  if (date >= lastWeek) return 'Previous 7 Days'

  return 'Older'
}

export default function ChatHistory({
  onNewChat,
  onSelectConversation,
  onToggleHistory,
  activeConversation,
}) {
  const [search, setSearch] = useState('')
  const [conversations, setConversations] = useState([])
  const [loading, setLoading] = useState(true)
  const [editingId, setEditingId] = useState(null)
  const [editingTitle, setEditingTitle] = useState('')
  const [error, setError] = useState('')

  // Load conversation history.
  const loadConversations = useCallback(async () => {
    try {
      setError('')

      const data = await getConversations()

      const items = Array.isArray(data)
        ? data
        : data.conversations || []

      setConversations(items)
    } catch (err) {
      console.error('Conversation history error:', err)
      setError('Unable to load conversation history.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadConversations()

    const handleRefresh = () => {
      loadConversations()
    }

    window.addEventListener(
      'studybuddy:conversation-updated',
      handleRefresh
    )

    return () => {
      window.removeEventListener(
        'studybuddy:conversation-updated',
        handleRefresh
      )
    }
  }, [loadConversations])

  // Search conversations.
  const filtered = conversations.filter((chat) =>
    (chat.title || 'New conversation')
      .toLowerCase()
      .includes(search.toLowerCase())
  )

  const groupOrder = [
    'Today',
    'Yesterday',
    'Previous 7 Days',
    'Older',
  ]

  const groups = groupOrder.filter((group) =>
    filtered.some(
      (chat) => getDateGroup(chat.updated_at) === group
    )
  )

  // Rename a conversation.
  const handleRename = async (conversationId) => {
    if (!editingTitle.trim()) return

    try {
      await renameConversation(
        conversationId,
        editingTitle.trim()
      )

      setEditingId(null)
      setEditingTitle('')

      await loadConversations()
    } catch (err) {
      console.error('Rename failed:', err)
      setError('Unable to rename this conversation.')
    }
  }

  // Delete a conversation.
  const handleDelete = async (conversationId) => {
    const confirmed = window.confirm(
      'Delete this conversation permanently?'
    )

    if (!confirmed) return

    try {
      await deleteConversation(conversationId)

      if (activeConversation === conversationId) {
        onNewChat()
      }

      await loadConversations()
    } catch (err) {
      console.error('Delete failed:', err)
      setError('Unable to delete this conversation.')
    }
  }

  // Open a saved conversation.
  const handleSelect = (conversation) => {
    if (editingId === conversation.id) return

    onSelectConversation(conversation)
  }

  return (
    <aside className="history-panel">

      {/* Header */}
      <div className="history-header">
        <div>
          <h3>History</h3>
          <span>Your conversations</span>
        </div>

        <div className="history-header-actions">
          <button
            type="button"
            className="history-new-button"
            onClick={onNewChat}
            title="Start a new conversation"
            aria-label="Start a new conversation"
          >
            <Plus size={16} />
          </button>

          <button
            type="button"
            className="history-new-button"
            onClick={onToggleHistory}
            title="Close conversation history"
            aria-label="Close conversation history"
          >
            <PanelRightClose size={17} />
          </button>
        </div>
      </div>

      {/* Search */}
      <div className="history-search">
        <Search size={15} />

        <input
          type="text"
          placeholder="Search conversations..."
          value={search}
          onChange={(event) =>
            setSearch(event.target.value)
          }
        />
      </div>

      {/* Conversation list */}
      <div className="history-list">

        {loading && (
          <div className="history-empty">
            Loading conversations...
          </div>
        )}

        {error && (
          <div className="history-empty" role="alert">
            {error}
          </div>
        )}

        {!loading &&
          !error &&
          groups.map((group) => (
            <div className="history-group" key={group}>

              <div className="history-date">
                <Clock3 size={12} />
                {group}
              </div>

              {filtered
                .filter(
                  (chat) =>
                    getDateGroup(chat.updated_at) === group
                )
                .map((chat) => (
                  <div
                    key={chat.id}
                    className={`history-item ${
                      String(activeConversation) ===
                      String(chat.id)
                        ? 'history-item-active'
                        : ''
                    }`}
                  >

                    {/* Conversation selection */}
                    <button
                      type="button"
                      className="history-item-select"
                      onClick={() => handleSelect(chat)}
                      title={chat.title}
                    >
                      <MessageCircle size={15} />

                      <span>
                        {chat.title || 'New conversation'}
                      </span>
                    </button>

                    {/* Rename and delete */}
                    <div className="history-item-actions">

                      <button
                        type="button"
                        title="Rename conversation"
                        aria-label="Rename conversation"
                        onClick={() => {
                          setEditingId(chat.id)
                          setEditingTitle(
                            chat.title || ''
                          )
                        }}
                      >
                        <Pencil size={13} />
                      </button>

                      <button
                        type="button"
                        title="Delete conversation"
                        aria-label="Delete conversation"
                        onClick={() =>
                          handleDelete(chat.id)
                        }
                      >
                        <Trash2 size={13} />
                      </button>

                    </div>

                    {/* Rename editor */}
                    {editingId === chat.id && (
                      <div className="history-rename">

                        <input
                          autoFocus
                          value={editingTitle}
                          maxLength={100}
                          onChange={(event) =>
                            setEditingTitle(
                              event.target.value
                            )
                          }
                          onKeyDown={(event) => {
                            if (event.key === 'Enter') {
                              handleRename(chat.id)
                            }

                            if (event.key === 'Escape') {
                              setEditingId(null)
                              setEditingTitle('')
                            }
                          }}
                        />

                        <button
                          type="button"
                          onClick={() =>
                            handleRename(chat.id)
                          }
                          title="Save name"
                        >
                          <Check size={14} />
                        </button>

                        <button
                          type="button"
                          onClick={() => {
                            setEditingId(null)
                            setEditingTitle('')
                          }}
                          title="Cancel"
                        >
                          <X size={14} />
                        </button>

                      </div>
                    )}

                  </div>
                ))}

            </div>
          ))}

        {!loading &&
          !error &&
          filtered.length === 0 && (
            <div className="history-empty">
              {search
                ? 'No matching conversations'
                : 'No saved conversations yet'}
            </div>
          )}

      </div>

      {/* Footer */}
      <div className="history-footer">
        <PanelRightClose size={15} />
        <span>Conversation history</span>
      </div>

    </aside>
  )
}
