<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../services/api'

const route = useRoute()
const router = useRouter()

const diagnosis = ref('')
const prescription = ref('')
const notes = ref('')

const appointment_id = route.params.id

const submitTreatment = async () => {
  try {
    await api.post(`/doctor/treatment/${appointment_id}`, {
      diagnosis: diagnosis.value,
      prescription: prescription.value,
      notes: notes.value
    })

    alert("Treatment added successfully")
    router.push('/doctor')
  } catch (err) {
    alert(err.response?.data?.message || "Error adding treatment")
  }
}
</script>

<template>
  <div class="card p-4">
    <h3>Add Treatment</h3>

    <textarea v-model="diagnosis" class="form-control mb-2" placeholder="Diagnosis"></textarea>
    <textarea v-model="prescription" class="form-control mb-2" placeholder="Prescription"></textarea>
    <textarea v-model="notes" class="form-control mb-3" placeholder="Notes"></textarea>

    <button @click="submitTreatment" class="btn btn-success">
      Submit
    </button>
  </div>
</template>