<script setup>
import { ref, onMounted } from 'vue'
import api from '../services/api'

const email = ref('')
const password = ref('')
const full_name = ref('')
const phone = ref('')
const specialization = ref('')
const department_id = ref('')
const departments = ref([])

onMounted(async () => {
  try {
    const res = await api.get('/admin/departments')
    departments.value = res.data
  } catch (err) {
    console.error(err)
  }
})

const createDoctor = async () => {
  try {
    await api.post('/admin/doctor', {
      email: email.value,
      password: password.value,
      full_name: full_name.value,
      phone: phone.value,
      specialization: specialization.value,
      department_id: department_id.value
    })

    alert('Doctor created successfully')

  } catch (err) {
    alert(err.response?.data?.message || 'Error creating doctor')
  }
}
</script>

<template>
  <div class="card p-4">
    <h3>Create Doctor</h3>

    <input v-model="full_name" class="form-control mb-2" placeholder="Full Name" />
    <input v-model="email" class="form-control mb-2" placeholder="Email" />
    <input v-model="password" type="password" class="form-control mb-2" placeholder="Password" />
    <input v-model="phone" class="form-control mb-2" placeholder="Phone" />
    <input v-model="specialization" class="form-control mb-2" placeholder="Specialization" />

    <!-- Dropdown Instead of Manual ID -->
    <select v-model="department_id" class="form-select mb-3">
      <option value="" disabled>Select Department</option>
      <option
        v-for="dept in departments"
        :key="dept.id"
        :value="dept.id"
      >
        {{ dept.name }}
      </option>
    </select>

    <button @click="createDoctor" class="btn btn-primary">
      Create Doctor
    </button>
  </div>
</template>