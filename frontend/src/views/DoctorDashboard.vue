<script setup>
import { onMounted, ref, computed } from 'vue'
import api from '../services/api'
import { RouterLink } from 'vue-router'

const appointments = ref([])

const loadAppointments = async () => {
  try {
    const res = await api.get('/appointments')
    appointments.value = res.data
  } catch (err) {
    console.error(err)
  }
}

const bookedAppointments = computed(() =>
  appointments.value.filter((a) => a.status === 'Booked')
)

const completedAppointments = computed(() =>
  appointments.value.filter((a) => a.status === 'Completed')
)

const patientList = computed(() => {
  const map = new Map()
  appointments.value.forEach((a) => {
    if (!map.has(a.patient_name)) {
      map.set(a.patient_name, {
        name: a.patient_name,
        total: 0,
        booked: 0,
        completed: 0
      })
    }

    const row = map.get(a.patient_name)
    row.total += 1
    if (a.status === 'Booked') row.booked += 1
    if (a.status === 'Completed') row.completed += 1
  })

  return Array.from(map.values())
})

onMounted(loadAppointments)
</script>

<template>
  <div class="card shadow-sm p-3">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h2 class="mb-0">Doctor Dashboard</h2>
      <RouterLink to="/doctor/availability" class="btn btn-success btn-sm">
        Add Availability
      </RouterLink>
    </div>

    <div class="row mb-4">
      <div class="col-md-4">
        <div class="card text-center p-2">
          <div class="text-muted">Total Appointments</div>
          <h4 class="mb-0">{{ appointments.length }}</h4>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card text-center p-2">
          <div class="text-muted">Upcoming (Booked)</div>
          <h4 class="mb-0">{{ bookedAppointments.length }}</h4>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card text-center p-2">
          <div class="text-muted">Completed</div>
          <h4 class="mb-0">{{ completedAppointments.length }}</h4>
        </div>
      </div>
    </div>

    <h5>Patients List</h5>
    <table class="table table-bordered table-sm mb-4">
      <thead class="table-light">
        <tr>
          <th>Patient</th>
          <th>Total Visits</th>
          <th>Booked</th>
          <th>Completed</th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="patientList.length === 0">
          <td colspan="4" class="text-center text-muted">No patients assigned</td>
        </tr>
        <tr v-for="p in patientList" :key="p.name">
          <td>{{ p.name }}</td>
          <td>{{ p.total }}</td>
          <td>{{ p.booked }}</td>
          <td>{{ p.completed }}</td>
        </tr>
      </tbody>
    </table>

    <h5>Appointments</h5>
    <table class="table table-bordered table-sm">
      <thead class="table-light">
        <tr>
          <th>ID</th>
          <th>Patient</th>
          <th>Date</th>
          <th>Time</th>
          <th>Status</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="appointments.length === 0">
          <td colspan="6" class="text-center text-muted">No appointments assigned</td>
        </tr>
        <tr v-for="a in appointments" :key="a.id">
          <td>{{ a.id }}</td>
          <td>{{ a.patient_name }}</td>
          <td>{{ a.date }}</td>
          <td>{{ a.time }}</td>
          <td>
            <span
              :class="{
                'badge bg-success': a.status === 'Completed',
                'badge bg-danger': a.status === 'Cancelled',
                'badge bg-warning text-dark': a.status === 'Booked'
              }"
            >
              {{ a.status }}
            </span>
          </td>
          <td>
            <RouterLink
              v-if="a.status === 'Booked'"
              :to="`/doctor/treatment/${a.id}`"
              class="btn btn-sm btn-primary"
            >
              Add Treatment
            </RouterLink>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
