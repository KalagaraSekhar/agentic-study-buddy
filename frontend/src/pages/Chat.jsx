import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Sparkles,
  Bot,
  User,
  RotateCcw,
  AlertCircle,
} from 'lucide-react'

import NeuralCore from '../components/NeuralCore'
import ChatComposer from '../components/ChatComposer'
import {
  sendChatMessage,
  getConversation,
} from '../services/api'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import rehypeHighlight from 'rehype-highlight'

function CodeBlock({ children }) {
  const [copied, setCopied] = useState(false)

  const extractCode = (node) => {
    if (typeof node === 'string') return node
    if (typeof node === 'number') return String(node)

    if (Array.isArray(node)) {
      return node.map(extractCode).join('')
    }

    if (node?.props?.children !== undefined) {
      return extractCode(node.props.children)
    }

    return ''
  }

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(extractCode(children))
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (error) {
      console.error('Copy failed:', error)
    }
  }

  return (
    <div className="code-block-wrapper">
      <div className="code-block-toolbar">
        <span>CODE</span>

        <button
          type="button"
          className="copy-code-button"
          onClick={handleCopy}
        >
          {copied ? '✓ Copied' : 'Copy code'}
        </button>
      </div>

      <pre>
        {children}
      </pre>
    </div>
  )
}

export default function Chat() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [activeConversationId, setActiveConversationId] = useState(null)
  const messageEndRef = useRef(null)

  useEffect(() => {
    messageEndRef.current?.scrollIntoView({
      behavior: 'smooth',
      block: 'end',
    })
  }, [messages, loading])

  useEffect(() => {
    const handleNewChat = () => {
      setMessages([])
      setError('')
      setLoading(false)
      setActiveConversationId(null)
    }

    window.addEventListener('studybuddy:new-chat', handleNewChat)

    return () => {
      window.removeEventListener('studybuddy:new-chat', handleNewChat)
    }
  }, [])

  useEffect(() => {
  let requestId = 0

  const handleOpenConversation = async (event) => {
    const conversationId = event.detail

    if (!conversationId) return

    const currentRequest = ++requestId

    setLoading(true)
    setError('')
    setActiveConversationId(conversationId)
    setMessages([])

    try {
      const data = await getConversation(conversationId)

      if (currentRequest !== requestId) return

      const conversation = data.conversation || data
      const historyMessages =
        conversation.messages || data.messages || []

      const restoredMessages = historyMessages.map((message) => ({
        id: message.id ?? crypto.randomUUID(),
        role: message.role,
        content: message.content,
      }))

      setMessages(restoredMessages)
    } catch (err) {
      if (currentRequest !== requestId) return

      console.error('Failed to open conversation:', err)

      setError(
        err.response?.data?.detail ||
        'Unable to load this conversation. Please try again.'
      )
    } finally {
      if (currentRequest === requestId) {
        setLoading(false)
      }
    }
  }

  window.addEventListener(
    'studybuddy:open-chat',
    handleOpenConversation
  )

  return () => {
    requestId++
    window.removeEventListener(
      'studybuddy:open-chat',
      handleOpenConversation
    )
  }
}, [])


const renderMessage = (content) => (
  <div className="markdown-content">
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      rehypePlugins={[rehypeHighlight]}
      components={{
        pre: CodeBlock,
      }}
    >
      {content}
    </ReactMarkdown>
  </div>
)

  const handleSend = async (text) => {
  const trimmedMessage = text.trim()

  if (!trimmedMessage || loading) return

  const userMessage = {
    id: crypto.randomUUID(),
    role: 'user',
    content: trimmedMessage,
  }

  setMessages((previous) => [...previous, userMessage])
  setLoading(true)
  setError('')

  try {
    const result = await sendChatMessage(
      trimmedMessage,
      activeConversationId
    )

    if (!result?.response || !result?.conversation_id) {
      throw new Error('The AI service returned an incomplete response.')
    }

    setActiveConversationId(result.conversation_id)
    window.dispatchEvent(
  new CustomEvent('studybuddy:conversation-active', {
    detail: result.conversation_id,
  })
)

window.dispatchEvent(
  new Event('studybuddy:conversation-updated')
)

    const assistantMessage = {
      id: crypto.randomUUID(),
      role: 'assistant',
      content: result.response,
      requestId: result.request_id,
    }

    setMessages((previous) => [...previous, assistantMessage])
  } catch (err) {
    console.error('Chat API error:', err)

    let message = 'Unable to get a response. Please try again.'

    if (err.response?.status === 401) {
      message = 'Please sign in with a valid account before using the AI assistant.'
    } else if (err.response?.status === 503) {
      message = 'The AI agent is currently unavailable. Please try again shortly.'
    } else if (err.response?.status === 502) {
      message = 'The AI model could not complete your request. Please try again.'
    } else if (err.code === 'ERR_NETWORK') {
      message = 'Cannot connect to the backend. Check that FastAPI is running on port 8000.'
    } else if (err.response?.data?.detail) {
      message = err.response.data.detail
    } else if (err.message) {
      message = err.message
    }

    setError(message)
  } finally {
    setLoading(false)
  }
}
  const handleRegenerate = async () => {
  if (loading || messages.length === 0) return

  const lastUserIndex = messages.map((m) => m.role).lastIndexOf('user')

  if (lastUserIndex === -1) return

  const previousMessages = messages.slice(0, lastUserIndex + 1)
  const latestQuestion = messages[lastUserIndex].content

  const conversationContext = previousMessages
    .slice(0, -1)
    .slice(-10)
    .map((message) => {
      const speaker = message.role === 'user' ? 'Student' : 'Assistant'
      return `${speaker}: ${message.content}`
    })
    .join('\n\n')

  const contextualMessage = conversationContext
    ? `Previous conversation:\n${conversationContext}\n\nStudent: ${latestQuestion}\n\nGenerate a fresh response to the latest student message.`
    : latestQuestion

  setMessages(previousMessages)
  setLoading(true)
  setError('')

  try {
    const result = await sendChatMessage(contextualMessage)

    if (!result?.response) {
      throw new Error('The AI service returned an empty response.')
    }

    setMessages((previous) => [
      ...previous,
      {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: result.response,
        requestId: result.request_id,
      },
    ])
  } catch (err) {
    console.error('Regenerate API error:', err)

    let errorMessage = 'Unable to regenerate the response. Please try again.'

    if (err.response?.status === 401) {
      errorMessage = 'Please sign in again to continue.'
    } else if (err.response?.status === 503) {
      errorMessage = 'The AI agent is currently unavailable.'
    } else if (err.response?.status === 502) {
      errorMessage = 'The AI model could not complete your request.'
    } else if (err.code === 'ERR_NETWORK') {
      errorMessage = 'Cannot connect to the backend. Check that FastAPI is running.'
    } else if (err.response?.data?.detail) {
      errorMessage = err.response.data.detail
    }

    setError(errorMessage)
  } finally {
    setLoading(false)
  }
}

  const startNewChat = () => {
  if (loading) return

  setMessages([])
  setError('')
  setActiveConversationId(null)

  window.dispatchEvent(new Event('studybuddy:new-chat'))
}

  const suggestions = [
    {
      title: 'Explain a concept',
      description: 'Break down difficult topics simply',
      prompt: 'Explain a difficult computer science concept with an example.',
    },
    {
      title: 'Prepare for interviews',
      description: 'Practice technical interview questions',
      prompt: 'Help me prepare for a software engineering interview.',
    },
    {
      title: 'Build a study plan',
      description: 'Organize your learning goals',
      prompt: 'Help me create a structured study plan.',
    },
  ]

  return (
    <main className="chat-workspace">
      <AnimatePresence mode="wait">
        {messages.length === 0 ? (
          <motion.section
            key="welcome"
            className="welcome-screen"
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.35 }}
          >
            <div className="assistant-status">
              <span className="status-pulse" />
              AGENTIC STUDY BUDDY
            </div>

            <div className="neural-stage">
              <div className="neural-aura" />
              <NeuralCore />
            </div>

            <div className="welcome-copy">
              <span className="eyebrow">
                YOUR PERSONAL LEARNING COMPANION
              </span>

              <h1>
                Think deeper.
                <br />
                <span>Learn smarter.</span>
              </h1>

              <p>
                Your intelligent study companion is ready to help you
                understand concepts, solve problems, and reach your goals.
              </p>
            </div>

            <div className="suggestion-grid">
              {suggestions.map((item) => (
                <button
                  key={item.title}
                  className="suggestion-card"
                  onClick={() => handleSend(item.prompt)}
                  disabled={loading}
                >
                  <Sparkles size={16} />
                  <strong>{item.title}</strong>
                  <span>{item.description}</span>
                </button>
              ))}
            </div>

            <div className="welcome-composer">
              <ChatComposer onSend={handleSend} loading={loading} />
            </div>
          </motion.section>
        ) : (
          <motion.section
            key="conversation"
            className="conversation-screen"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
          >
            <div className="conversation-heading">
              <div>
                <span className="eyebrow">AI STUDY SESSION</span>
                <h2>Your learning conversation</h2>
              </div>

              <button
                className="new-session-button"
                onClick={startNewChat}
                disabled={loading}
              >
                <RotateCcw size={15} />
                New session
              </button>
            </div>

            <div className="message-list">
              {messages.map((message) => (
                <motion.article
                  key={message.id}
                  className={`message-row message-${message.role}`}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                >
                  <div className="message-avatar">
                    {message.role === 'user' ? (
                      <User size={17} />
                    ) : (
                      <Bot size={17} />
                    )}
                  </div>

                  <div className="message-content">
  <span className="message-author">
    {message.role === 'user' ? 'You' : 'Study Buddy'}
  </span>

  {message.role === 'assistant'
    ? renderMessage(message.content)
    : <p>{message.content}</p>}

  {message.role === 'assistant' &&
    message.id === messages[messages.length - 1]?.id && (
      <button
        className="regenerate-button"
        onClick={handleRegenerate}
        disabled={loading}
        type="button"
      >
        <RotateCcw size={14} />
        Regenerate response
      </button>
    )}
</div>
                </motion.article>
              ))}

              {loading && (
                <motion.article
                  className="message-row message-assistant"
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                >
                  <div className="message-avatar">
                    <Bot size={17} />
                  </div>

                  <div className="message-content">
                    <span className="message-author">Study Buddy</span>
                    <div className="typing-indicator" aria-label="AI is responding">
                      <span />
                      <span />
                      <span />
                    </div>
                  </div>
                </motion.article>
              )}

              {error && (
                <div className="backend-notice" role="alert">
                  <AlertCircle size={17} />
                  <div>
                    <strong>Unable to complete your request</strong>
                    <p>{error}</p>
                  </div>
                </div>
              )}

              <div ref={messageEndRef} />
            </div>

            <div className="conversation-composer">
              <ChatComposer onSend={handleSend} loading={loading} />
              <span className="composer-disclaimer">
                Responses are generated by your AI study assistant.
              </span>
            </div>
          </motion.section>
        )}
      </AnimatePresence>
    </main>
  )
} 