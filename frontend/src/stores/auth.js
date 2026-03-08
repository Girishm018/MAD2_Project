import { defineStore } from 'pinia'
import api from '../services/api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    auth_token: localStorage.getItem('auth_token') || '',
    role: localStorage.getItem('role') || '',
    email: localStorage.getItem('email') || ''
  }),

  actions: {
    async login(credentials) {
      const res = await api.post('/login', credentials)

      const user = res.data.user_details

      this.auth_token = user.auth_token
      this.role = user.roles[0]   // admin / doctor / patient
      this.email = user.email

      localStorage.setItem('auth_token', this.auth_token)
      localStorage.setItem('role', this.role)
      localStorage.setItem('email', this.email)
    },

    logout() {
      this.auth_token = ''
      this.role = ''
      this.email = ''

      localStorage.removeItem('auth_token')
      localStorage.removeItem('role')
      localStorage.removeItem('email')
    }
  }
})