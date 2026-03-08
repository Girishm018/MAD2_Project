<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../services/api'

const route    = useRoute()
const router   = useRouter()
const doctorId = Number(route.params.id)

const departments = ref([])
const form = ref({
  full_name:        '',
  phone:            '',
  specialization:   '',
  department_id:    '',
  experience_years: 0,
  bio:              '',
  blacklisted:      false,
})

const loading    = ref(false)
const saving     = ref(false)
const successMsg = ref('')
const errorMsg   = ref('')

/* ── helpers ── */
const loadDepartments = async () => {
  try {
    const res = await api.get('/admin/departments')
    departments.value = res.data
  } catch {
    /* non-fatal */
  }
}

const loadDoctor = async () => {
  loading.value = true
  try {
    // AdminSearchDoctorsAPI returns all doctors when no filter given
    const res    = await api.get('/admin/doctors/search')
    const doctor = res.data.find(d => d.id === doctorId)

    if (!doctor) {
      errorMsg.value = 'Doctor not found.'
      return
    }

    form.value.full_name        = doctor.full_name        || ''
    form.value.phone            = doctor.phone            || ''
    form.value.specialization   = doctor.specialization   || ''
    form.value.experience_years = doctor.experience_years || 0
    form.value.bio              = doctor.bio              || ''
    form.value.blacklisted      = doctor.blacklisted      || false

    // Match department name → id
    const dept = departments.value.find(d => d.name === doctor.department)
    form.value.department_id = dept ? dept.id : ''
  } catch (err) {
    errorMsg.value = 'Failed to load doctor details.'
  } finally {
    loading.value = false
  }
}

const saveDoctor = async () => {
  errorMsg.value   = ''
  successMsg.value = ''

  if (!form.value.full_name.trim()) {
    errorMsg.value = 'Full name is required.'
    return
  }

  saving.value = true
  try {
    await api.put(`/admin/doctor/${doctorId}`, {
      full_name:        form.value.full_name,
      phone:            form.value.phone,
      specialization:   form.value.specialization,
      department_id:    form.value.department_id || null,
      experience_years: Number(form.value.experience_years),
      bio:              form.value.bio,
      blacklisted:      form.value.blacklisted,
    })
    successMsg.value = 'Doctor profile updated successfully!'
  } catch (err) {
    errorMsg.value = err.response?.data?.message || 'Failed to update doctor.'
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  await loadDepartments()
  await loadDoctor()
})
</script>

<template>
  <div class="container py-4" style="max-width: 620px">

    <!-- Header -->
    <div class="d-flex align-items-center gap-2 mb-4">
      <button class="btn btn-sm btn-outline-secondary" @click="router.back()">← Back</button>
      <h4 class="mb-0">Edit Doctor Profile</h4>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="text-center py-5 text-muted">
      <span class="spinner-border spinner-border-sm me-2"></span>Loading doctor details…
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
               placeholder="Doctor's full name" />
      </div>

      <!-- Phone -->
      <div class="mb-3">
        <label class="form-label fw-semibold">Phone</label>
        <input v-model="form.phone" type="tel" class="form-control"
               placeholder="Phone number" />
      </div>

      <!-- Specialization -->
      <div class="mb-3">
        <label class="form-label fw-semibold">Specialization</label>
        <input v-model="form.specialization" type="text" class="form-control"
               placeholder="e.g. Cardiologist, Dermatologist" />
      </div>

      <!-- Department -->
      <div class="mb-3">
        <label class="form-label fw-semibold">Department</label>
        <select v-model="form.department_id" class="form-select">
          <option value="">-- Select Department --</option>
          <option v-for="dept in departments" :key="dept.id" :value="dept.id">
            {{ dept.name }}
          </option>
        </select>
      </div>

      <!-- Experience -->
      <div class="mb-3">
        <label class="form-label fw-semibold">Experience (years)</label>
        <input v-model="form.experience_years" type="number" min="0" max="60"
               class="form-control" />
      </div>

      <!-- Bio -->
      <div class="mb-3">
        <label class="form-label fw-semibold">Bio</label>
        <textarea v-model="form.bio" class="form-control" rows="3"
                  placeholder="Brief description about the doctor"></textarea>
      </div>

      <!-- Blacklist toggle -->
      <div class="mb-4 p-3 rounded border"
           :class="form.blacklisted ? 'border-danger bg-danger bg-opacity-10' : 'border-light bg-light'">
        <div class="form-check form-switch">
          <input v-model="form.blacklisted" class="form-check-input" type="checkbox"
                 id="blacklistToggle" />
          <label class="form-check-label fw-semibold" for="blacklistToggle">
            <span v-if="form.blacklisted" class="text-danger">⚠ Doctor is Blacklisted</span>
            <span v-else class="text-success">✓ Doctor is Active</span>
          </label>
        </div>
        <div class="form-text mt-1">
          Blacklisted doctors cannot receive new appointments.
        </div>
      </div>

      <!-- Actions -->
      <div class="d-flex gap-2">
        <button @click="saveDoctor" :disabled="saving" class="btn btn-primary flex-grow-1">
          <span v-if="saving">
            <span class="spinner-border spinner-border-sm me-1"></span>Saving…
          </span>
          <span v-else>Save Changes</span>
        </button>
        <button @click="router.back()" class="btn btn-outline-secondary">Cancel</button>
      </div>

    </div>
  </div>
</template>