<template>
  <div class="login-view">
    <div class="container-fluid h-100">
      <div class="row h-100">
        <!-- Left side - Branding -->
        <div class="col-lg-6 branding-section d-none d-lg-flex">
          <div class="branding-content">
            <div class="brand-logo mb-4">
              <i class="bi bi-shield-check display-1 text-white"></i>
            </div>
            <h1 class="display-4 text-white mb-4">
              Intelligent Security Center
            </h1>
            <p class="lead text-white-50 mb-5">
              Advanced AI-powered email security with transparent decision-making and comprehensive threat protection.
            </p>
            <div class="features-list">
              <div class="feature-item d-flex align-items-center mb-3">
                <i class="bi bi-cpu text-white me-3 fs-4"></i>
                <span class="text-white">AI-Powered Threat Detection</span>
              </div>
              <div class="feature-item d-flex align-items-center mb-3">
                <i class="bi bi-eye text-white me-3 fs-4"></i>
                <span class="text-white">Chain-of-Thought Explanations</span>
              </div>
              <div class="feature-item d-flex align-items-center mb-3">
                <i class="bi bi-shield-lock text-white me-3 fs-4"></i>
                <span class="text-white">Enterprise-Grade Security</span>
              </div>
              <div class="feature-item d-flex align-items-center">
                <i class="bi bi-graph-up text-white me-3 fs-4"></i>
                <span class="text-white">Real-Time Performance Monitoring</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Right side - Login Form -->
        <div class="col-lg-6 login-section d-flex align-items-center">
          <div class="w-100">
            <LoginForm />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import LoginForm from '@/components/auth/LoginForm.vue'
</script>

<style scoped>
.login-view {
  min-height: 100vh;
  background-color: #f8f9fa;
}

.branding-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  overflow: hidden;
}

.branding-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.1'%3E%3Ccircle cx='30' cy='30' r='2'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E") repeat;
  opacity: 0.3;
}

.branding-content {
  position: relative;
  z-index: 2;
  padding: 3rem;
  display: flex;
  flex-direction: column;
  justify-content: center;
  height: 100%;
  max-width: 500px;
  margin: 0 auto;
}

.login-section {
  padding: 2rem;
  background-color: #ffffff;
}

.feature-item {
  animation: fadeInUp 0.6s ease-out;
  animation-fill-mode: both;
}

.feature-item:nth-child(1) { animation-delay: 0.1s; }
.feature-item:nth-child(2) { animation-delay: 0.2s; }
.feature-item:nth-child(3) { animation-delay: 0.3s; }
.feature-item:nth-child(4) { animation-delay: 0.4s; }

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (max-width: 991.98px) {
  .login-section {
    min-height: 100vh;
  }
}
</style> 