<script setup>
import { ref } from 'vue'
import api from '../services/api'

const available_date = ref('')
const start_time = ref('')
const end_time = ref('')

const addAvailability = async () => {
  try {
    await api.post('/doctor/availability', {
      available_date: available_date.value,
      start_time: start_time.value,
      end_time: end_time.value
    })

    alert("Availability added successfully")

    available_date.value = ''
    start_time.value = ''
    end_time.value = ''

  } catch (err) {
    alert(err.response?.data?.message || "Error adding availability")
  }
}
</script>

<template>
  <div class="card p-4">
    <h3>Add Availability</h3>

    <div class="mb-3">
      <label>Date</label>
      <input type="date" v-model="available_date" class="form-control" />
    </div>

    <div class="mb-3">
      <label>Start Time</label>
      <input type="time" v-model="start_time" class="form-control" />
    </div>

    <div class="mb-3">
      <label>End Time</label>
      <input type="time" v-model="end_time" class="form-control" />
    </div>

    <button @click="addAvailability" class="btn btn-primary">
      Add Availability
    </button>
  </div>
</template>