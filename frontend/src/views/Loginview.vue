<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { RouterLink } from 'vue-router'

const email = ref('')
const password = ref('')
const router = useRouter()
const auth = useAuthStore()

const handleLogin = async () => {
  try {
    await auth.login({
      email: email.value,
      password: password.value
    })

    if (auth.role === 'admin') router.push('/admin')
    else if (auth.role === 'doctor') router.push('/doctor')
    else if (auth.role === 'patient') router.push('/patient') 

  } catch (err) {
    alert(err.response?.data?.message || 'Login failed')
  }
}
</script>

<template>
  <div class="card mx-auto" style="max-width:400px">
    <div class="card-body">
      <h3 class="text-center mb-3">Login</h3>

      <input v-model="email" class="form-control mb-2" placeholder="Email" />
      <input v-model="password" type="password" class="form-control mb-3" placeholder="Password" />

      <button @click="handleLogin" type="button" class="btn btn-primary w-100">
        Login
      </button>
      <p class="text-center mt-3">
       Don't have an account?
      <RouterLink to="/register">Register</RouterLink>
      </p>
      <p class="text-center mt-2 mb-0">
        <RouterLink to="/">Back to Home</RouterLink>
      </p>
    </div>
  </div>
</template>
