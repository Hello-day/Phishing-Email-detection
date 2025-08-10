<template>
  <div class="login-form">
    <div class="card shadow">
      <div class="card-header text-center py-4">
        <h4 class="mb-0">
          <i class="bi bi-shield-lock me-2"></i>
          Intelligent Security Center
        </h4>
        <p class="text-muted mb-0">Sign in to your account</p>
      </div>
      <div class="card-body p-4">
        <form @submit.prevent="handleLogin">
          <!-- Email Field -->
          <div class="mb-3">
            <label for="email" class="form-label">Email Address</label>
            <div class="input-group">
              <span class="input-group-text">
                <i class="bi bi-envelope"></i>
              </span>
                             <input
                 id="email"
                 v-model="formData.username"
                 type="email"
                 class="form-control"
                 :class="{ 'is-invalid': emailError }"
                 placeholder="Enter your email"
                 required
                 autocomplete="email"
                 @blur="validateEmail"
               >
            </div>
            <div v-if="emailError" class="invalid-feedback">
              {{ emailError }}
            </div>
          </div>

          <!-- Password Field -->
          <div class="mb-4">
            <label for="password" class="form-label">Password</label>
            <div class="input-group">
              <span class="input-group-text">
                <i class="bi bi-lock"></i>
              </span>
              <input
                id="password"
                v-model="formData.password"
                :type="showPassword ? 'text' : 'password'"
                class="form-control"
                :class="{ 'is-invalid': passwordError }"
                placeholder="Enter your password"
                required
                autocomplete="current-password"
                @blur="validatePassword"
              >
              <button
                type="button"
                class="btn btn-outline-secondary"
                @click="showPassword = !showPassword"
              >
                <i :class="showPassword ? 'bi-eye-slash' : 'bi-eye'"></i>
              </button>
            </div>
            <div v-if="passwordError" class="invalid-feedback">
              {{ passwordError }}
            </div>
          </div>

          <!-- Remember Me & Forgot Password -->
          <div class="row mb-4">
            <div class="col-md-6">
              <div class="form-check">
                <input
                  id="rememberMe"
                  v-model="formData.rememberMe"
                  class="form-check-input"
                  type="checkbox"
                >
                <label class="form-check-label" for="rememberMe">
                  Remember me
                </label>
              </div>
            </div>
            <div class="col-md-6 text-end">
              <router-link to="/forgot-password" class="text-decoration-none">
                Forgot password?
              </router-link>
            </div>
          </div>

          <!-- Submit Button -->
          <div class="d-grid mb-3">
            <button
              type="submit"
              class="btn btn-primary btn-lg"
              :disabled="!isFormValid || isLoading"
            >
              <span v-if="isLoading" class="spinner-border spinner-border-sm me-2"></span>
              <i v-else class="bi bi-box-arrow-in-right me-2"></i>
              {{ isLoading ? 'Signing in...' : 'Sign In' }}
            </button>
          </div>

          <!-- Register Link -->
          <div class="text-center">
            <span class="text-muted">Don't have an account?</span>
            <router-link to="/register" class="text-decoration-none ms-1">
              Create Account
            </router-link>
          </div>
        </form>
      </div>
    </div>

    <!-- Error Alert -->
    <div v-if="error" class="alert alert-danger mt-3">
      <i class="bi bi-exclamation-triangle me-2"></i>
      {{ error }}
    </div>

    <!-- Security Notice -->
    <div class="security-notice mt-4">
      <div class="card border-info">
        <div class="card-body">
          <div class="d-flex align-items-center">
            <i class="bi bi-info-circle text-info me-2"></i>
            <small class="text-muted">
              Your login activity is monitored for security purposes. 
              By signing in, you agree to our security policies.
            </small>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import type { LoginRequest } from '@/types/user'

// Router and Store
const router = useRouter()
const authStore = useAuthStore()

// Form state
const formData = ref<LoginRequest & { rememberMe: boolean }>({
  username: '',
  password: '',
  rememberMe: false
})
const showPassword = ref(false)

// Validation state
const emailError = ref('')
const passwordError = ref('')

// Computed properties
const isLoading = computed(() => authStore.isLoading)
const error = computed(() => authStore.error)

const isFormValid = computed(() => {
  return formData.value.username.trim() &&
         formData.value.password.trim() &&
         !emailError.value &&
         !passwordError.value
})

// Validation methods
const validateEmail = (): void => {
  const email = formData.value.username.trim()
  emailError.value = ''
  
  if (!email) {
    emailError.value = 'Email is required'
    return
  }
  
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!emailRegex.test(email)) {
    emailError.value = 'Please enter a valid email address'
  }
}

const validatePassword = (): void => {
  const password = formData.value.password
  passwordError.value = ''
  
  if (!password) {
    passwordError.value = 'Password is required'
    return
  }
  
  if (password.length < 6) {
    passwordError.value = 'Password must be at least 6 characters'
  }
}

// Form submission
const handleLogin = async (): Promise<void> => {
  // Validate all fields
  validateEmail()
  validatePassword()
  
  if (!isFormValid.value) return
  
  try {
    const loginData: LoginRequest = {
      username: formData.value.username.trim(),
      password: formData.value.password
    }
    
    const success = await authStore.login(loginData)
    
    if (success) {
      // Redirect to dashboard or intended route
      const redirect = router.currentRoute.value.query.redirect as string
      router.push(redirect || '/dashboard')
    }
  } catch (error) {
    // Error is handled by the store
    console.error('Login failed:', error)
  }
}
</script>

<style scoped>
.login-form {
  max-width: 400px;
  margin: 2rem auto;
}

.card {
  border: none;
  border-radius: 1rem;
}

.card-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 1rem 1rem 0 0 !important;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 0.5rem;
  padding: 0.75rem;
  font-weight: 500;
}

.btn-primary:hover {
  background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.2);
}

.input-group-text {
  background-color: #f8f9fa;
  border-color: #ced4da;
}

.form-control:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 0.2rem rgba(102, 126, 234, 0.25);
}

.security-notice .card {
  background-color: #f8f9fa;
}

.invalid-feedback {
  display: block;
}

a {
  color: #667eea;
}

a:hover {
  color: #5a6fd8;
}
</style>