<script setup>
import { RouterView, RouterLink, useRouter } from 'vue-router'
import { computed } from 'vue'
import { useAuthStore } from './stores/auth'
import api from './services/api'

const auth = useAuthStore()
const router = useRouter()
const homeRoute = computed(() => {
  if (!auth.auth_token) return '/'
  if (auth.role === 'admin') return '/admin'
  if (auth.role === 'doctor') return '/doctor'
  if (auth.role === 'patient') return '/patient'
  return '/'
})

const handleLogout = async () => {
  try {
    await api.post('/logout')
  } catch (err) {
    console.log("Logout error")
  }

  auth.logout()
  router.push('/')
}
</script>

<template>
  <nav class="navbar navbar-dark bg-primary px-3">
    <RouterLink class="navbar-brand text-white" :to="homeRoute">
      Hospital Management
    </RouterLink>

    <div v-if="auth.auth_token">
      <span class="text-white me-3">
        {{ auth.email }} ({{ auth.role }})
      </span>

      <button class="btn btn-light btn-sm" @click="handleLogout">
        Logout
      </button>
    </div>
  </nav>

  <div class="container mt-4">
    <RouterView />
  </div>
</template>
