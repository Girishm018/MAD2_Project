<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../services/api'

const router = useRouter()

const form = ref({
  full_name: '',
  email: '',
  phone: '',
  new_password: '',
  confirm_password: ''
})

const loading = ref(false)
const saving  = ref(false)
const successMsg = ref('')
const errorMsg   = ref('')

const loadProfile = async () => {
  loading.value = true
  try {
    const res = await api.get('/patient/profile')
    form.value.full_name = res.data.full_name || ''
    form.value.email     = res.data.email     || ''
    form.value.phone     = res.data.phone     || ''
  } catch (err) {
    errorMsg.value = 'Failed to load profile.'
  } finally {
    loading.value = false
  }
}

const saveProfile = async () => {
  errorMsg.value   = ''
  successMsg.value = ''

  if (!form.value.full_name.trim()) {
    errorMsg.value = 'Full name is required.'
    return
  }
  if (form.value.new_password && form.value.new_password.length < 6) {
    errorMsg.value = 'Password must be at least 6 characters.'
    return
  }
  if (form.value.new_password !== form.value.confirm_password) {
    errorMsg.value = 'Passwords do not match.'
    return
  }

  saving.value = true
  try {
    const payload = {
      full_name: form.value.full_name,
      phone:     form.value.phone,
    }
    if (form.value.new_password) payload.new_password = form.value.new_password

    await api.put('/patient/profile', payload)
    successMsg.value = 'Profile updated successfully!'
    form.value.new_password     = ''
    form.value.confirm_password = ''
  } catch (err) {
    errorMsg.value = err.response?.data?.message || 'Failed to update profile.'
  } finally {
    saving.value = false
  }
}

onMounted(loadProfile)
</script>

<template>
  <div class="container py-4" style="max-width: 560px">

    <div class="d-flex align-items-center gap-2 mb-4">
      <button class="btn btn-sm btn-outline-secondary" @click="router.back()">← Back</button>
      <h4 class="mb-0">Edit My Profile</h4>
    </div>

    <div v-if="loading" class="text-center py-5 text-muted">
      <span class="spinner-border spinner-border-sm me-2"></span>Loading profile…
    </div>

    <div v-else class="card shadow-sm p-4">

      <div v-if="successMsg" class="alert alert-success py-2">{{ successMsg }}</div>
      <div v-if="errorMsg"   class="alert alert-danger  py-2">{{ errorMsg   }}</div>

      <!-- Full Name -->
      <div class="mb-3">
        <label class="form-label fw-semibold">
          Full Name <span class="text-danger">*</span>
        </label>
        <input v-model="form.full_name" type="text" class="form-control"
               placeholder="Enter your full name" />
      </div>

      <!-- Email (read-only) -->
      <div class="mb-3">
        <label class="form-label fw-semibold">Email</label>
        <input v-model="form.email" type="email" class="form-control bg-light" disabled />
        <div class="form-text">Email cannot be changed.</div>
      </div>

      <!-- Phone -->
      <div class="mb-3">
        <label class="form-label fw-semibold">Phone</label>
        <input v-model="form.phone" type="tel" class="form-control"
               placeholder="Enter phone number" />
      </div>

      <hr class="my-3" />
      <p class="text-muted small mb-3">
        Leave password fields blank to keep your current password.
      </p>

      <!-- New Password -->
      <div class="mb-3">
        <label class="form-label fw-semibold">New Password</label>
        <input v-model="form.new_password" type="password" class="form-control"
               placeholder="Min. 6 characters" />
      </div>

      <!-- Confirm Password -->
      <div class="mb-4">
        <label class="form-label fw-semibold">Confirm New Password</label>
        <input v-model="form.confirm_password" type="password" class="form-control"
               placeholder="Repeat new password" />
        <div v-if="form.confirm_password && form.new_password !== form.confirm_password"
             class="form-text text-danger">
          Passwords do not match.
        </div>
      </div>

      <button @click="saveProfile" :disabled="saving" class="btn btn-primary w-100">
        <span v-if="saving">
          <span class="spinner-border spinner-border-sm me-1"></span>Saving…
        </span>
        <span v-else>Save Changes</span>
      </button>

    </div>
  </div>
</template>