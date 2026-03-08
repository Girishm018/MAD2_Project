<script setup>
import { RouterLink } from 'vue-router'
</script>

<template>
  <section class="landing-wrap rounded-4 overflow-hidden shadow-sm">
    <div class="row g-0 align-items-stretch">
      <div class="col-lg-6 p-4 p-md-5 d-flex flex-column justify-content-center hero-left">
        <div class="badge text-bg-light mb-3 px-3 py-2">Hospital Management System</div>
        <h1 class="display-6 fw-bold mb-3">Care coordination made simple</h1>
        <p class="lead text-secondary mb-4">
          Manage appointments, treatments, doctors, and patient history from one secure platform.
        </p>

        <div class="d-flex gap-2 flex-wrap mb-4">
          <RouterLink to="/login" class="btn btn-primary btn-lg px-4">Sign In</RouterLink>
          <RouterLink to="/register" class="btn btn-outline-primary btn-lg px-4">Patient Register</RouterLink>
        </div>

        <div class="row g-2">
          <div class="col-sm-6">
            <div class="feature-chip">Role-based access</div>
          </div>
          <div class="col-sm-6">
            <div class="feature-chip">Doctor availability</div>
          </div>
          <div class="col-sm-6">
            <div class="feature-chip">Smart appointment flow</div>
          </div>
          <div class="col-sm-6">
            <div class="feature-chip">Treatment history + CSV</div>
          </div>
        </div>
      </div>

      <div class="col-lg-6 hero-right p-4 p-md-5 d-flex align-items-center justify-content-center">
        <img
          src="/hospital-hero.svg"
          alt="Hospital Management"
          class="img-fluid hero-image"
        />
      </div>
    </div>
  </section>
</template>

<style scoped>
.landing-wrap {
  background: linear-gradient(135deg, #f7fbff 0%, #eef7ff 45%, #f4fffb 100%);
  border: 1px solid #dbe7f5;
}

.hero-left {
  min-height: 70vh;
}

.hero-right {
  min-height: 70vh;
  background: radial-gradient(circle at 20% 20%, #ffffff 0%, #e8f2ff 70%, #dcecff 100%);
}

.hero-image {
  max-height: 460px;
  width: 100%;
  object-fit: contain;
  border-radius: 16px;
  border: 1px solid #d9e7fb;
  background: #fff;
}

.feature-chip {
  border: 1px solid #c9def9;
  background: #ffffff;
  border-radius: 10px;
  padding: 10px 12px;
  font-size: 0.95rem;
  color: #214163;
}

@media (max-width: 991px) {
  .hero-left,
  .hero-right {
    min-height: auto;
  }

  .hero-image {
    max-height: 320px;
  }
}
</style>
