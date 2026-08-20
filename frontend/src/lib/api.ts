import axios, { AxiosError } from 'axios'

const API_URL = 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Error handler
const handleError = (error: any) => {
  if (error.response?.status === 503) {
    return { error: 'Backend service unavailable' }
  }
  if (error.response?.status === 404) {
    return { error: 'Not found' }
  }
  if (error.message === 'Network Error') {
    return { error: `Cannot connect to API at ${API_URL}` }
  }
  return { error: error.response?.data?.detail || error.message }
}

export const apiClient = {
  // Health
  health: async () => {
    try {
      const res = await api.get('/health')
      return res.data
    } catch (error) {
      return handleError(error)
    }
  },

  // Devices
  devices: {
    list: async (page = 1, pageSize = 50, filters: any = {}) => {
      try {
        const res = await api.get('/devices', {
          params: { page, page_size: pageSize, ...filters }
        })
        return {
          success: true,
          total: res.data.total,
          page: res.data.page,
          page_size: res.data.page_size,
          devices: res.data.devices
        }
      } catch (error) {
        return { success: false, ...handleError(error) }
      }
    },

    get: async (id: number) => {
      try {
        const res = await api.get(`/devices/${id}`)
        return { success: true, ...res.data }
      } catch (error) {
        return { success: false, ...handleError(error) }
      }
    },

    summary: async () => {
      try {
        const res = await api.get('/devices/summary/overview')
        return { success: true, ...res.data }
      } catch (error) {
        return { success: false, ...handleError(error) }
      }
    }
  },

  // Risk
  risk: {
    distribution: async () => {
      try {
        const res = await api.get('/risk/distribution')
        return { success: true, ...res.data }
      } catch (error) {
        return { success: false, ...handleError(error) }
      }
    },

    drivers: async () => {
      try {
        const res = await api.get('/risk/drivers')
        return { success: true, ...res.data }
      } catch (error) {
        return { success: false, ...handleError(error) }
      }
    },

    statistics: async () => {
      try {
        const res = await api.get('/risk/statistics')
        return { success: true, ...res.data }
      } catch (error) {
        return { success: false, ...handleError(error) }
      }
    }
  },

  // Alerts
  alerts: {
    list: async (page = 1, pageSize = 50) => {
      try {
        const res = await api.get('/alerts', {
          params: { page, page_size: pageSize }
        })
        return {
          success: true,
          total: res.data.total,
          alerts: res.data.alerts
        }
      } catch (error) {
        return { success: false, ...handleError(error) }
      }
    }
  },

  // Tickets
  tickets: {
    list: async (page = 1, pageSize = 50) => {
      try {
        const res = await api.get('/tickets', {
          params: { page, page_size: pageSize }
        })
        return {
          success: true,
          total: res.data.total,
          tickets: res.data.tickets
        }
      } catch (error) {
        return { success: false, ...handleError(error) }
      }
    },

    get: async (id: string) => {
      try {
        const res = await api.get(`/tickets/${id}`)
        return { success: true, ...res.data }
      } catch (error) {
        return { success: false, ...handleError(error) }
      }
    }
  },

  // Audit
  audit: {
    list: async (page = 1, pageSize = 50) => {
      try {
        const res = await api.get('/audit', {
          params: { page, page_size: pageSize }
        })
        return {
          success: true,
          total: res.data.total,
          events: res.data.events
        }
      } catch (error) {
        return { success: false, ...handleError(error) }
      }
    }
  },

  // AI
  ai: {
    chat: async (deviceId: number, message: string) => {
      try {
        const res = await api.post('/ai/chat', {
          device_id: deviceId,
          message
        })
        return {
          success: true,
          response: res.data.response,
          device_id: res.data.device_id
        }
      } catch (error) {
        return { success: false, ...handleError(error) }
      }
    }
  }
}
