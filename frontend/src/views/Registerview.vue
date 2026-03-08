<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../services/api'

const email = ref('')
const password = ref('')
const full_name = ref('')
const phone = ref('')

const router = useRouter()

const handleRegister = async () => {
  try {
    await api.post('/register', {
      email: email.value,
      password: password.value,
      full_name: full_name.value,
      phone: phone.value
    })

    alert("Registration successful")
    router.push('/login')
  } catch (err) {
    alert(err.response?.data?.message || "Registration failed")
  }
}
</script>

<template>
  <div class="card mx-auto" style="max-width:400px">
    <div class="card-body">
      <h3 class="text-center mb-3">Register</h3>

      <input v-model="full_name" class="form-control mb-2" placeholder="Full Name" />
      <input v-model="email" class="form-control mb-2" placeholder="Email" />
      <input v-model="phone" class="form-control mb-2" placeholder="Phone" />
      <input v-model="password" type="password" class="form-control mb-3" placeholder="Password" />

      <button @click="handleRegister" class="btn btn-primary w-100">
        Register
      </button>
    </div>
  </div>
</template>
