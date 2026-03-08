import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: {
    'Content-Type': 'application/json'
  }
})

// Automatically attach auth token
api.interceptors.request.use((config) => {

  const token = localStorage.getItem('auth_token')

  if (token) {
    config.headers['Authentication-Token'] = token
  }

  return config
})

export default api 