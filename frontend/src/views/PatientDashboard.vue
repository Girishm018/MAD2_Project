<script setup>
import { ref, onMounted, computed } from 'vue'
import { RouterLink } from 'vue-router'
import api from '../services/api'

const appointments = ref([])
const doctors = ref([])

const selectedDepartment = ref('')
const departmentDoctors = ref([])
const selectedDoctor = ref(null)
const availability = ref([])

const loadAppointments = async () => {
  try {
    const res = await api.get('/appointments')
    appointments.value = res.data
  } catch (err) {
    console.error(err)
  }
}

const loadDoctors = async () => {
  try {
    const res = await api.get('/doctors')
    doctors.value = res.data
  } catch (err) {
    console.error(err)
  }
}

const departments = computed(() => {
  const values = doctors.value
    .map((d) => d.department || 'General')
    .filter(Boolean)
  return [...new Set(values)]
})

const selectDepartment = (departmentName) => {
  selectedDepartment.value = departmentName
  departmentDoctors.value = doctors.value.filter(
    (d) => (d.department || 'General') === departmentName
  )
  selectedDoctor.value = null
  availability.value = []
}

const viewDoctorDetails = (doctor) => {
  selectedDoctor.value = doctor
}

const checkAvailability = async (doctor) => {
  try {
    selectedDoctor.value = doctor
    const res = await api.get(`/doctor/${doctor.id}/availability`)
    availability.value = res.data
  } catch (err) {
    alert(err.response?.data?.message || 'Unable to load availability')
  }
}

const cancelAppointment = async (id) => {
  try {
    await api.put(`/patient/cancel/${id}`)
    await loadAppointments()
  } catch (err) {
    alert(err.response?.data?.message || 'Error cancelling appointment')
  }
}

onMounted(async () => {
  await Promise.all([loadAppointments(), loadDoctors()])
})
</script>

<template>
  <div class="card shadow-sm p-3">
    <div class="d-flex justify-content-between align-items-center mb-2">
      <h2 class="mb-0">Patient Dashboard</h2>
      <div class="d-flex gap-2">
        <RouterLink to="/patient/book" class="btn btn-sm btn-primary">Book</RouterLink>
        <RouterLink to="/patient/history" class="btn btn-sm btn-success">History</RouterLink>
        <RouterLink to="/patient/profile/edit" class="btn btn-sm btn-danger">
         Edit Profile
        </RouterLink>
      </div>
    </div>

    <h5 class="mt-2">Departments</h5>
    <table class="table table-bordered table-sm mb-4">
      <tbody>
        <tr v-if="departments.length === 0">
          <td class="text-muted text-center">No departments found</td>
        </tr>
        <tr v-for="dept in departments" :key="dept">
          <td>{{ dept }}</td>
          <td class="text-end" style="width: 170px">
            <button class="btn btn-outline-primary btn-sm" @click="selectDepartment(dept)">
              View details
            </button>
          </td>
        </tr>
      </tbody>
    </table>

    <h5>Upcoming Appointments</h5>
    <table class="table table-bordered table-sm mb-4">
      <thead class="table-light">
        <tr>
          <th>#</th>
          <th>Doctor</th>
          <th>Date</th>
          <th>Time</th>
          <th>Status</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="appointments.length === 0">
          <td colspan="6" class="text-center text-muted">No appointments found</td>
        </tr>
        <tr v-for="(a, idx) in appointments" :key="a.id">
          <td>{{ idx + 1 }}</td>
          <td>{{ a.doctor_name }}</td>
          <td>{{ a.date }}</td>
          <td>{{ a.time }}</td>
          <td>{{ a.status }}</td>
          <td>
            <button
              v-if="a.status === 'Booked'"
              class="btn btn-sm btn-outline-danger"
              @click="cancelAppointment(a.id)"
            >
              Cancel
            </button>
          </td>
        </tr>
      </tbody>
    </table>

    <div v-if="selectedDepartment" class="card border p-3 mb-3">
      <div class="d-flex justify-content-between align-items-center mb-2">
        <h5 class="mb-0">Department: {{ selectedDepartment }}</h5>
        <RouterLink to="/patient/history" class="btn btn-sm btn-outline-secondary">History</RouterLink>
      </div>
      <p class="text-muted mb-2">Doctors available in this department</p>

      <table class="table table-bordered table-sm mb-0">
        <thead class="table-light">
          <tr>
            <th>Doctor</th>
            <th>Email</th>
            <th class="text-end">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="departmentDoctors.length === 0">
            <td colspan="3" class="text-center text-muted">No doctors available</td>
          </tr>
          <tr v-for="doc in departmentDoctors" :key="doc.id">
            <td>{{ doc.full_name }}</td>
            <td>{{ doc.email }}</td>
            <td class="text-end">
              <button class="btn btn-sm btn-outline-primary me-2" @click="checkAvailability(doc)">
                Check availability
              </button>
              <button class="btn btn-sm btn-outline-secondary" @click="viewDoctorDetails(doc)">
                View details
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="selectedDoctor" class="card border p-3 mb-3">
      <h5 class="mb-1">{{ selectedDoctor.full_name }}</h5>
      <p class="mb-1">Department: {{ selectedDoctor.department || 'General' }}</p>
      <p class="mb-0 text-muted">Email: {{ selectedDoctor.email }} | Phone: {{ selectedDoctor.phone || '-' }}</p>
    </div>

    <div v-if="selectedDoctor && availability.length" class="card border p-3">
      <h5 class="mb-2">Doctor Availability ({{ selectedDoctor.full_name }})</h5>
      <table class="table table-bordered table-sm mb-2">
        <thead class="table-light">
          <tr>
            <th>Date</th>
            <th>Start</th>
            <th>End</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="slot in availability" :key="`${slot.date}-${slot.start_time}`">
            <td>{{ slot.date }}</td>
            <td>{{ slot.start_time }}</td>
            <td>{{ slot.end_time || '-' }}</td>
          </tr>
        </tbody>
      </table>
      <RouterLink to="/patient/book" class="btn btn-sm btn-primary" style="width: fit-content">
        Book appointment
      </RouterLink>
    </div>
  </div>
</template>
