import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8002/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 180000, // 3分钟超时，LLM调用需要较长时间
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth-storage')
    if (token) {
      try {
        const { state } = JSON.parse(token)
        if (state?.token) {
          config.headers.Authorization = `Bearer ${state.token}`
        }
      } catch (e) {
        console.error('Failed to parse auth state')
      }
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth-storage')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// Tickets API
export const ticketApi = {
  list: (params?: any) => api.get('/tickets/', { params }),
  get: (id: number) => api.get(`/tickets/${id}`),
  create: (data: any) => api.post('/tickets/', data),
  update: (id: number, data: any) => api.put(`/tickets/${id}`, data),
  delete: (id: number) => api.delete(`/tickets/${id}`),
  process: (id: number, action: string) => api.post(`/tickets/${id}/process`, null, { params: { action } }),
  transfer: (id: number, reason?: string) => api.post('/tickets/transfer/' + id, { reason }),
  updateStatus: (id: number, status: string) => api.patch(`/tickets/${id}/status`, { status }),
  stats: () => api.get('/tickets/stats/overview'),
}

// FAQ API
export const faqApi = {
  list: (params?: any) => api.get('/faq/', { params }),
  get: (id: number) => api.get(`/faq/${id}`),
  create: (data: any) => api.post('/faq/', data),
  update: (id: number, data: any) => api.put(`/faq/${id}`, data),
  delete: (id: number) => api.delete(`/faq/${id}`),
  search: (q: string, category?: string) => api.get('/faq/search', { params: { q, category } }),
  toggle: (id: number) => api.post(`/faq/${id}/toggle`),
  stats: () => api.get('/faq/stats/overview'),
}

// Teams API
export const teamApi = {
  list: () => api.get('/teams/'),
  get: (id: number) => api.get(`/teams/${id}`),
  create: (data: any) => api.post('/teams/', data),
  update: (id: number, data: any) => api.put(`/teams/${id}`, data),
  delete: (id: number) => api.delete(`/teams/${id}`),
  stats: (id: number) => api.get(`/teams/${id}/stats`),
}

// Users API
export const userApi = {
  list: (params?: any) => api.get('/users/', { params }),
  get: (id: number) => api.get(`/users/${id}`),
  create: (data: any) => api.post('/users/', data),
  update: (id: number, data: any) => api.put(`/users/${id}`, data),
  delete: (id: number) => api.delete(`/users/${id}`),
  login: (data: any) => api.post('/users/login', data),
  logout: (id: number) => api.post(`/users/logout/${id}`),
}

// Agent API
export const agentApi = {
  analyze: (data: any) => api.post('/agent/analyze', data),
  reply: (title: string, content: string, category?: string) =>
    api.post('/agent/reply', null, { params: { title, content, category } }),
  capabilities: () => api.get('/agent/capabilities'),
  health: () => api.get('/agent/health'),
}

export default api
