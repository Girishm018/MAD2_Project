<script setup>
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import api from '../services/api'

const appointments = ref([])
const stats   = ref({ total_doctors: 0, total_patients: 0, total_appointments: 0 })
const loading = ref(false)

const doctorSearch  = ref({ name: '', specialization: '' })
const patientSearch = ref({ name: '', id: '', phone: '', email: '' })
const doctors  = ref([])
const patients = ref([])

/* ── load stats + appointments ── */
const loadStatsAndAppointments = async () => {
  loading.value = true
  try {
    const [apptRes, statsRes] = await Promise.all([
      api.get('/appointments'),
      api.get('/admin/stats'),
    ])
    appointments.value = apptRes.data
    stats.value        = statsRes.data
  } catch (err) {
    alert(err.response?.data?.message || 'Failed to load admin dashboard')
  } finally {
    loading.value = false
  }
}

/* ── appointment status ── */
const updateAppointmentStatus = async (appointmentId, status) => {
  try {
    // correct URL: /admin/appointment/:id/status
    await api.put(`/admin/appointment/${appointmentId}/status`, { status })
    await loadStatsAndAppointments()
  } catch (err) {
    alert(err.response?.data?.message || 'Failed to update appointment status')
  }
}

/* ── doctor search ── */
const searchDoctors = async () => {
  try {
    const res = await api.get('/admin/doctors/search', {
      params: {
        name:           doctorSearch.value.name,
        specialization: doctorSearch.value.specialization,
      },
    })
    doctors.value = res.data
  } catch (err) {
    alert(err.response?.data?.message || 'Failed to search doctors')
  }
}

/* ── patient search ── */
const searchPatients = async () => {
  try {
    const res = await api.get('/admin/patients/search', {
      params: {
        name:  patientSearch.value.name,
        id:    patientSearch.value.id,
        phone: patientSearch.value.phone,
        email: patientSearch.value.email,
      },
    })
    patients.value = res.data
  } catch (err) {
    alert(err.response?.data?.message || 'Failed to search patients')
  }
}

/* ── blacklist toggles ── */
const toggleDoctorBlacklist = async (doctor) => {
  try {
    await api.put(`/admin/doctor/${doctor.id}`, {
      blacklisted: !doctor.blacklisted,
    })
    await searchDoctors()
  } catch (err) {
    alert(err.response?.data?.message || 'Failed to update doctor status')
  }
}

const togglePatientBlacklist = async (patient) => {
  try {
    await api.put(`/admin/patient/${patient.id}/blacklist`, {
      blacklisted: !patient.blacklisted,
    })
    await searchPatients()
  } catch (err) {
    alert(err.response?.data?.message || 'Failed to update patient status')
  }
}

onMounted(async () => {
  await loadStatsAndAppointments()
  await Promise.all([searchDoctors(), searchPatients()])
})
</script>

<template>
  <div class="container py-4">
    <h2 class="mb-4">Admin Dashboard</h2>

    <!-- ── Top action buttons ── -->
    <div class="mb-4 d-flex flex-wrap gap-2">
      <RouterLink to="/admin/create-department" class="btn btn-success">
        + Create Department
      </RouterLink>
      <RouterLink to="/admin/create-doctor" class="btn btn-primary">
        + Create Doctor
      </RouterLink>
    </div>

    <!-- ── Stats cards ── -->
    <div class="row mb-4 g-3">
      <div class="col-md-4">
        <div class="card text-center p-3 shadow-sm">
          <h6 class="text-muted mb-1">Total Doctors</h6>
          <h2 class="mb-0">{{ stats.total_doctors }}</h2>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card text-center p-3 shadow-sm">
          <h6 class="text-muted mb-1">Total Patients</h6>
          <h2 class="mb-0">{{ stats.total_patients }}</h2>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card text-center p-3 shadow-sm">
          <h6 class="text-muted mb-1">Total Appointments</h6>
          <h2 class="mb-0">{{ stats.total_appointments }}</h2>
        </div>
      </div>
    </div>

    <!-- ── Appointments ── -->
    <h4 class="mt-2 mb-2">Manage Appointments</h4>
    <div v-if="loading" class="text-muted mb-3">
      <span class="spinner-border spinner-border-sm me-1"></span>Loading…
    </div>

    <div class="table-responsive mb-5">
      <table class="table table-bordered table-striped table-sm">
        <thead class="table-dark">
          <tr>
            <th>ID</th>
            <th>Patient</th>
            <th>Doctor</th>
            <th>Date &amp; Time</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="!loading && appointments.length === 0">
            <td colspan="6" class="text-center text-muted">No appointments found</td>
          </tr>
          <tr v-for="a in appointments" :key="a.id">
            <td>{{ a.id }}</td>
            <td>{{ a.patient_name }}</td>
            <td>{{ a.doctor_name }}</td>
            <td>{{ a.date }} {{ a.time }}</td>
            <td>
              <span class="badge"
                :class="{
                  'bg-success':              a.status === 'Completed',
                  'bg-danger':               a.status === 'Cancelled',
                  'bg-warning text-dark':    a.status === 'Booked',
                }">
                {{ a.status }}
              </span>
            </td>
            <td>
              <button class="btn btn-sm btn-success me-1"
                @click="updateAppointmentStatus(a.id, 'Completed')"
                :disabled="a.status !== 'Booked'">
                Complete
              </button>
              <button class="btn btn-sm btn-danger"
                @click="updateAppointmentStatus(a.id, 'Cancelled')"
                :disabled="a.status !== 'Booked'">
                Cancel
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- ── Search Doctors ── -->
    <h4 class="mb-2">Search Doctors</h4>
    <div class="row g-2 mb-3">
      <div class="col-md-4">
        <input v-model="doctorSearch.name" class="form-control"
               placeholder="Doctor name" />
      </div>
      <div class="col-md-4">
        <input v-model="doctorSearch.specialization" class="form-control"
               placeholder="Specialization / Department" />
      </div>
      <div class="col-md-2">
        <button class="btn btn-primary w-100" @click="searchDoctors">Search</button>
      </div>
    </div>

    <div class="table-responsive mb-5">
      <table class="table table-bordered table-sm">
        <thead class="table-dark">
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Specialization</th>
            <th>Department</th>
            <th>Email</th>
            <th>Phone</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="doctors.length === 0">
            <td colspan="8" class="text-center text-muted">No doctors found</td>
          </tr>
          <tr v-for="d in doctors" :key="d.id">
            <td>{{ d.id }}</td>
            <td>{{ d.full_name }}</td>
            <td>{{ d.specialization || '-' }}</td>
            <td>{{ d.department    || '-' }}</td>
            <td>{{ d.email }}</td>
            <td>{{ d.phone || '-' }}</td>
            <td>
              <span class="badge"
                :class="d.blacklisted ? 'bg-danger' : 'bg-success'">
                {{ d.blacklisted ? 'Blacklisted' : 'Active' }}
              </span>
            </td>
            <td class="d-flex gap-1 flex-wrap">
              <!-- ✅ Edit button inside v-for so d.id is valid -->
              <RouterLink :to="`/admin/doctor/${d.id}/edit`"
                class="btn btn-sm btn-outline-warning">
                Edit
              </RouterLink>
              <button class="btn btn-sm"
                :class="d.blacklisted ? 'btn-success' : 'btn-outline-danger'"
                @click="toggleDoctorBlacklist(d)">
                {{ d.blacklisted ? 'Unblacklist' : 'Blacklist' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- ── Search Patients ── -->
    <h4 class="mb-2">Search Patients</h4>
    <div class="row g-2 mb-3">
      <div class="col-md-3">
        <input v-model="patientSearch.name"  class="form-control" placeholder="Name" />
      </div>
      <div class="col-md-2">
        <input v-model="patientSearch.id"    class="form-control" placeholder="Patient ID" />
      </div>
      <div class="col-md-3">
        <input v-model="patientSearch.phone" class="form-control" placeholder="Phone" />
      </div>
      <div class="col-md-3">
        <input v-model="patientSearch.email" class="form-control" placeholder="Email" />
      </div>
      <div class="col-md-1">
        <button class="btn btn-primary w-100" @click="searchPatients">Go</button>
      </div>
    </div>

    <div class="table-responsive">
      <table class="table table-bordered table-sm">
        <thead class="table-dark">
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Email</th>
            <th>Phone</th>
            <th>Status</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="patients.length === 0">
            <td colspan="6" class="text-center text-muted">No patients found</td>
          </tr>
          <tr v-for="p in patients" :key="p.id">
            <td>{{ p.id }}</td>
            <td>{{ p.name }}</td>
            <td>{{ p.email }}</td>
            <td>{{ p.phone || '-' }}</td>
            <td>
              <span class="badge"
                :class="p.blacklisted ? 'bg-danger' : 'bg-success'">
                {{ p.blacklisted ? 'Blacklisted' : 'Active' }}
              </span>
            </td>
            <td>
              <button class="btn btn-sm"
                :class="p.blacklisted ? 'btn-success' : 'btn-outline-danger'"
                @click="togglePatientBlacklist(p)">
                {{ p.blacklisted ? 'Unblacklist' : 'Blacklist' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

  </div>
</template>