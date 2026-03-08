<script setup>
import { ref, onMounted } from 'vue'
import api from '../services/api'

const appointments = ref([])
const exporting = ref(false)
const exportMessage = ref('')

const loadAppointments = async () => {
  try {
    const res = await api.get('/appointments')
    appointments.value = res.data
  } catch (err) {
    console.error(err)
  }
}

const downloadReport = async () => {
  const response = await api.get('/patient/export/download', {
    responseType: 'blob'
  })

  const url = window.URL.createObjectURL(new Blob([response.data]))
  const a = document.createElement('a')
  a.href = url
  a.download = 'treatment_report.csv'
  document.body.appendChild(a)
  a.click()
  a.remove()
  window.URL.revokeObjectURL(url)
}

const tryDownloadWithRetry = async (maxRetry = 5) => {
  for (let i = 0; i < maxRetry; i += 1) {
    try {
      await downloadReport()
      return
    } catch (err) {
      if (i === maxRetry - 1) throw err
      await new Promise((resolve) => setTimeout(resolve, 1000))
    }
  }
}

const exportCSV = async () => {
  try {
    exporting.value = true
    exportMessage.value = 'Starting CSV export...'

    const startRes = await api.post('/patient/export')
    const taskId = startRes?.data?.task_id

    if (!taskId) {
      throw new Error('Task id missing from export API response')
    }

    let attempts = 0
    const maxAttempts = 60

    const poll = async () => {
      try {
        attempts += 1
        exportMessage.value = `Processing... (${attempts}s)`

        const statusRes = await api.get(`/patient/export/status/${taskId}`)
        const state = statusRes?.data?.state

        if (state === 'SUCCESS') {
          await tryDownloadWithRetry(5)
          exportMessage.value = 'CSV downloaded successfully'
          exporting.value = false
          return
        }

        if (state === 'FAILURE') {
          exportMessage.value = 'Export failed. Please try again.'
          exporting.value = false
          return
        }

        if (attempts >= maxAttempts) {
          exportMessage.value = 'Export timed out. Please try again.'
          exporting.value = false
          return
        }

        setTimeout(poll, 1000)
      } catch (err) {
        exportMessage.value = err.response?.data?.message || 'Export failed'
        exporting.value = false
      }
    }

    poll()
  } catch (err) {
    exportMessage.value = err.response?.data?.message || 'Export failed'
    exporting.value = false
  }
}

onMounted(loadAppointments)
</script>

<template>
  <div class="card shadow p-4">
    <h2 class="mb-3">My Treatment History</h2>

    <button @click="exportCSV" class="btn btn-success mb-3" :disabled="exporting">
      <span v-if="exporting" class="spinner-border spinner-border-sm me-2"></span>
      Export as CSV
    </button>

    <div v-if="exportMessage" class="alert alert-info py-2">
      {{ exportMessage }}
    </div>

    <table class="table table-bordered">
      <thead class="table-dark">
        <tr>
          <th>Date</th>
          <th>Doctor</th>
          <th>Status</th>
          <th>Diagnosis</th>
          <th>Prescription</th>
          <th>Notes</th>
        </tr>
      </thead>

      <tbody>
        <tr v-if="appointments.length === 0">
          <td colspan="6" class="text-center text-muted">
            No treatment history found
          </td>
        </tr>

        <tr v-for="a in appointments" :key="a.id">
          <td>{{ a.date }}</td>
          <td>{{ a.doctor_name }}</td>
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
          <td>{{ a.diagnosis || '-' }}</td>
          <td>{{ a.prescription || '-' }}</td>
          <td>{{ a.notes || '-' }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
