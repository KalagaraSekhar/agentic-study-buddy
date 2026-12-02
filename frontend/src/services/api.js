
import axios from 'axios'

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  'http://localhost:8000/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Attach the authenticated student's JWT automatically.
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

// Authentication
export async function loginUser(email, password) {
  const { data } = await api.post('/auth/login', {
    email,
    password,
  })

  localStorage.setItem('access_token', data.access_token)
  localStorage.setItem('study_buddy_user', JSON.stringify(data.user))

  return data
}

export async function registerUser(username, email, password) {
  const { data } = await api.post('/auth/register', {
    username,
    email,
    password,
  })

  localStorage.setItem('access_token', data.access_token)
  localStorage.setItem('study_buddy_user', JSON.stringify(data.user))

  return data
}

export async function getCurrentUser() {
  const { data } = await api.get('/auth/me')
  return data.user
}

export function logoutUser() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('study_buddy_user')
}

// AI chat
export async function sendChatMessage(message, conversationId = null) {
  const { data } = await api.post('/chat', {
    message,
    conversation_id: conversationId,
  })

  return data
}


// Conversation history
export async function getConversations() {
  const { data } = await api.get('/conversations')
  return data
}

export async function getConversation(conversationId) {
  const { data } = await api.get(`/conversations/${conversationId}`)
  return data
}

export async function createConversation() {
  const { data } = await api.post('/conversations')
  return data
}

export async function renameConversation(conversationId, title) {
  const { data } = await api.patch(`/conversations/${conversationId}`, {
    title,
  })
  return data
}

export async function deleteConversation(conversationId) {
  const { data } = await api.delete(`/conversations/${conversationId}`)
  return data
}


// User preferences / Settings
export async function getSettings() {
  const { data } = await api.get("/settings");
  return data;
}

export async function updateSettings(settings) {
  const { data } = await api.put("/settings", settings);
  return data;
}

export async function resetSettings() {
  const { data } = await api.post("/settings/reset");
  return data;
}


export default api
