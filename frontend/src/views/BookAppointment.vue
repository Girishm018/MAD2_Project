<script setup>
import { ref, watch, computed } from 'vue'
import api from '../services/api'

const doctors = ref([])
const availability = ref([])

const department = ref('')
const doctor_id = ref('')
const selected_slot = ref('')

const loadDoctors = async () => {
  const res = await api.get('/doctors')
  doctors.value = res.data
}

const loadAvailability = async () => {
  if (!doctor_id.value) return

  const res = await api.get(`/doctor/${doctor_id.value}/availability`)
  availability.value = res.data
  selected_slot.value = ''
}

watch(doctor_id, () => {
  loadAvailability()
})

watch(department, () => {
  doctor_id.value = ''
  selected_slot.value = ''
  availability.value = []
})

const bookAppointment = async () => {
  if (!selected_slot.value) {
    alert("Select a slot")
    return
  }

  const [date, time] = selected_slot.value.split('|')
  const slot = availability.value.find(
    (s) => s.date === date && s.start_time === time
  )

  if (!slot) {
    alert("Selected slot not found")
    return
  }

  if (slot.occupied) {
    alert("Slot already booked")
    return
  }

  try {
    await api.post('/patient/book', {
      doctor_id: doctor_id.value,
      appointment_date: date,
      appointment_time: time
    })

    alert("Appointment booked successfully")
    await loadAvailability()

  } catch (err) {
    alert(err.response?.data?.message || "Error booking")
    await loadAvailability()
  }
}

const availableCount = computed(
  () => availability.value.filter((s) => !s.occupied).length
)

const departments = computed(() => {
  const list = doctors.value
    .map((d) => d.department || 'General')
    .filter(Boolean)
  return [...new Set(list)]
})

const filteredDoctors = computed(() => {
  if (!department.value) return []
  return doctors.value.filter(
    (d) => (d.department || 'General') === department.value
  )
})

loadDoctors()
</script>

<template>
  <div class="card p-4">
    <h3>Book Appointment</h3>

    <div class="mb-3">
      <label>Select Department</label>
      <select v-model="department" class="form-select">
        <option value="">Select Department</option>
        <option v-for="dept in departments" :key="dept" :value="dept">
          {{ dept }}
        </option>
      </select>
    </div>

    <div class="mb-3">
      <label>Select Doctor</label>
      <select v-model="doctor_id" class="form-select" :disabled="!department">
        <option value="">Select Doctor</option>
        <option v-for="doc in filteredDoctors" :key="doc.id" :value="doc.id">
          {{ doc.full_name }}
        </option>
      </select>
      <small v-if="department && filteredDoctors.length === 0" class="text-danger">
        No doctors available in selected department
      </small>
    </div>

    <div class="mb-2" v-if="availability.length">
      <small class="text-muted">
        Available slots: {{ availableCount }} / {{ availability.length }}
      </small>
    </div>

    <div class="mb-3" v-if="availability.length">
      <label>Select Available Slot</label>
      <select v-model="selected_slot" class="form-select">
        <option value="">Select Slot</option>
        <option
          v-for="slot in availability"
          :key="slot.date + slot.start_time"
          :value="slot.date + '|' + slot.start_time"
          :disabled="slot.occupied"
        >
          {{ slot.date }} - {{ slot.start_time }}
          {{ slot.occupied ? '(Booked)' : '(Available)' }}
        </option>
      </select>
    </div>

    <button @click="bookAppointment" class="btn btn-primary">
      Book
    </button>
  </div>
</template>
