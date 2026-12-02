
import { useState } from 'react'
import {
  ArrowUp,
  Paperclip,
  Sparkles,
  Mic,
  Globe,
  X,
} from 'lucide-react'

export default function ChatComposer({ onSend, loading }) {
  const [message, setMessage] = useState('')
  const [reasoning, setReasoning] = useState(true)
  const [deepResearch, setDeepResearch] = useState(false)

  const submit = (event) => {
    event.preventDefault()

    const trimmed = message.trim()

    if (!trimmed || loading) return

    onSend(trimmed, { reasoning, deepResearch })
    setMessage('')
  }

  return (
    <form className="composer" onSubmit={submit}>
      <textarea
        value={message}
        onChange={(event) => setMessage(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault()
            submit(event)
          }
        }}
        placeholder="Ask anything. Let your AI study companion guide you..."
        rows={2}
        aria-label="Message your AI study assistant"
      />

      <div className="composer-toolbar">
        <div className="composer-tools">
          <button
            type="button"
            className="composer-icon"
            title="Attachments coming soon"
            aria-label="Attachments"
          >
            <Paperclip size={17} />
          </button>

          <button
            type="button"
            className={`composer-chip ${reasoning ? 'chip-active' : ''}`}
            onClick={() => setReasoning(!reasoning)}
          >
            <Sparkles size={14} />
            Reasoning
          </button>

          <button
            type="button"
            className={`composer-chip ${deepResearch ? 'chip-active' : ''}`}
            onClick={() => setDeepResearch(!deepResearch)}
          >
            <Globe size={14} />
            Deep Research
          </button>
        </div>

        <div className="composer-actions">
          <button
            type="button"
            className="composer-icon"
            title="Voice input coming soon"
            aria-label="Voice input"
          >
            <Mic size={17} />
          </button>

          <button
            type="submit"
            className="send-button"
            disabled={!message.trim() || loading}
            aria-label="Send message"
          >
            {loading ? (
              <span className="send-loading" />
            ) : (
              <ArrowUp size={20} />
            )}
          </button>
        </div>
      </div>
    </form>
  )
}
