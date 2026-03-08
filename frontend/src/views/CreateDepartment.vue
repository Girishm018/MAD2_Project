<script setup>
import { ref } from 'vue'
import api from '../services/api'

const name = ref('')
const description = ref('')

const createDepartment = async () => {
  try {
    await api.post('/admin/department', {
      name: name.value,
      description: description.value
    })

    alert('Department created successfully')
    name.value = ''
    description.value = ''
  } catch (err) {
    alert(err.response?.data?.message || 'Error creating department')
  }
}
</script>

<template>
  <div class="card p-4">
    <h3>Create Department</h3>

    <div class="mb-3">
      <label class="form-label">Department Name</label>
      <input v-model="name" class="form-control" />
    </div>

    <div class="mb-3">
      <label class="form-label">Description</label>
      <textarea v-model="description" class="form-control"></textarea>
    </div>

    <button @click="createDepartment" class="btn btn-primary">
      Create
    </button>
  </div>
</template>