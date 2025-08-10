<template>
  <div id="app" class="app">
    <!-- Authentication Layout -->
    <div v-if="isAuthLayout" class="auth-layout">
      <router-view />
    </div>

    <!-- Main Application Layout -->
    <div v-else class="main-layout">
      <div class="layout-container">
        <!-- Sidebar -->
        <SecuritySidebar v-if="isAuthenticated" class="sidebar-container" />
        
        <!-- Main Content Area -->
        <div class="content-container" :class="{ 'full-width': !isAuthenticated }">
          <!-- Page Header -->
          <SecurityHeader v-if="isAuthenticated" />
          
          <!-- Router View -->
          <main class="main-content">
            <router-view />
          </main>
        </div>
      </div>
    </div>

    <!-- Global Loading Overlay -->
    <div v-if="isGlobalLoading" class="global-loading-overlay">
      <div class="loading-spinner">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
        <p class="mt-3 text-muted">Loading...</p>
      </div>
    </div>

    <!-- Global Error Modal -->
    <div
      v-if="globalError"
      class="modal fade show d-block"
      tabindex="-1"
      style="background-color: rgba(0,0,0,0.5);"
    >
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title text-danger">
              <i class="bi bi-exclamation-triangle me-2"></i>
              System Error
            </h5>
            <button
              type="button"
              class="btn-close"
              @click="clearGlobalError"
            ></button>
          </div>
          <div class="modal-body">
            <p>{{ globalError }}</p>
            <small class="text-muted">
              If this error persists, please contact system administrator.
            </small>
          </div>
          <div class="modal-footer">
            <button
              type="button"
              class="btn btn-secondary"
              @click="clearGlobalError"
            >
              Close
            </button>
            <button
              type="button"
              class="btn btn-primary"
              @click="reloadApplication"
            >
              Reload App
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Toast Notifications Container -->
    <div class="toast-container position-fixed top-0 end-0 p-3">
      <div
        v-for="toast in toasts"
        :key="toast.id"
        class="toast show"
        role="alert"
      >
        <div class="toast-header">
          <i
            :class="getToastIcon(toast.type)"
            class="me-2"
          ></i>
          <strong class="me-auto">{{ getToastTitle(toast.type) }}</strong>
          <small class="text-muted">{{ formatToastTime(toast.timestamp) }}</small>
          <button
            type="button"
            class="btn-close"
            @click="removeToast(toast.id)"
          ></button>
        </div>
        <div class="toast-body">
          {{ toast.message }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, onErrorCaptured, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import SecuritySidebar from '@/components/layout/SecuritySidebar.vue'
import SecurityHeader from '@/components/layout/SecurityHeader.vue'

// Toast notification system
interface Toast {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  message: string
  timestamp: Date
}

// Global state
const route = useRoute()
const authStore = useAuthStore()
const isGlobalLoading = ref(false)
const globalError = ref('')
const toasts = ref<Toast[]>([])

// Computed properties
const isAuthenticated = computed(() => authStore.isAuthenticated)
const isAuthLayout = computed(() => {
  return route.meta.layout === 'auth' || 
         route.name === 'Login' || 
         route.name === 'Register' || 
         route.name === 'ForgotPassword'
})

// Toast management
const addToast = (type: Toast['type'], message: string): void => {
  const toast: Toast = {
    id: Date.now().toString(),
    type,
    message,
    timestamp: new Date()
  }
  
  toasts.value.push(toast)
  
  // Auto-remove toast after 5 seconds
  setTimeout(() => {
    removeToast(toast.id)
  }, 5000)
}

const removeToast = (id: string): void => {
  const index = toasts.value.findIndex(toast => toast.id === id)
  if (index > -1) {
    toasts.value.splice(index, 1)
  }
}

const getToastIcon = (type: Toast['type']): string => {
  const icons = {
    success: 'bi bi-check-circle-fill text-success',
    error: 'bi bi-exclamation-circle-fill text-danger',
    warning: 'bi bi-exclamation-triangle-fill text-warning',
    info: 'bi bi-info-circle-fill text-info'
  }
  return icons[type]
}

const getToastTitle = (type: Toast['type']): string => {
  const titles = {
    success: 'Success',
    error: 'Error',
    warning: 'Warning',
    info: 'Information'
  }
  return titles[type]
}

const formatToastTime = (timestamp: Date): string => {
  return timestamp.toLocaleTimeString('en-US', {
    hour: '2-digit',
    minute: '2-digit'
  })
}

// Global error handling
const setGlobalError = (error: string): void => {
  globalError.value = error
}

const clearGlobalError = (): void => {
  globalError.value = ''
}

const reloadApplication = (): void => {
  window.location.reload()
}

// Global loading state
const setGlobalLoading = (loading: boolean): void => {
  isGlobalLoading.value = loading
}

// Error boundary
onErrorCaptured((error: Error) => {
  console.error('Global error captured:', error)
  setGlobalError(`Application error: ${error.message}`)
  return false // Prevent error from propagating
})

// Application initialization
onMounted(async () => {
  try {
    setGlobalLoading(true)
    
    // Initialize authentication state
    await authStore.initializeAuth()
    
    // Add success toast for successful initialization
    addToast('info', 'Security Center initialized successfully')
    
  } catch (error: any) {
    console.error('Application initialization failed:', error)
    setGlobalError(`Failed to initialize application: ${error.message}`)
  } finally {
    setGlobalLoading(false)
  }
})

// Global event listeners for system-wide notifications
const handleGlobalSuccess = (event: CustomEvent) => {
  addToast('success', event.detail.message)
}

const handleGlobalError = (event: CustomEvent) => {
  addToast('error', event.detail.message)
}

const handleGlobalWarning = (event: CustomEvent) => {
  addToast('warning', event.detail.message)
}

const handleGlobalInfo = (event: CustomEvent) => {
  addToast('info', event.detail.message)
}

// Listen for global events
onMounted(() => {
  window.addEventListener('global-success', handleGlobalSuccess as EventListener)
  window.addEventListener('global-error', handleGlobalError as EventListener)
  window.addEventListener('global-warning', handleGlobalWarning as EventListener)
  window.addEventListener('global-info', handleGlobalInfo as EventListener)
})

// Expose global methods for use by child components
window.showToast = addToast
window.showGlobalError = setGlobalError
window.setGlobalLoading = setGlobalLoading
</script>

<style>
/* Global Application Styles */
#app {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  height: 100vh;
  background-color: #f8f9fa;
}

.app {
  height: 100vh;
  overflow: hidden;
}

/* Layout Styles */
.auth-layout {
  height: 100vh;
  overflow: auto;
}

.main-layout {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.layout-container {
  display: flex;
  height: 100vh;
  overflow: hidden;
}

.sidebar-container {
  flex-shrink: 0;
  z-index: 1000;
}

.content-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.content-container.full-width {
  width: 100%;
}

.main-content {
  flex: 1;
  overflow: auto;
  padding: 1rem;
  background-color: #f8f9fa;
}

/* Global Loading Overlay */
.global-loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(255, 255, 255, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  backdrop-filter: blur(4px);
}

.loading-spinner {
  text-align: center;
  background: white;
  padding: 2rem;
  border-radius: 1rem;
  box-shadow: 0 10px 30px rgba(0,0,0,0.1);
}

/* Toast Notifications */
.toast-container {
  z-index: 1055;
  max-height: 90vh;
  overflow-y: auto;
}

.toast {
  margin-bottom: 0.5rem;
  border: none;
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

/* Global Modal Styles */
.modal.show {
  display: block !important;
}

/* Responsive Design */
@media (max-width: 768px) {
  .layout-container {
    flex-direction: column;
  }
  
  .sidebar-container {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    height: auto;
    z-index: 1050;
  }
  
  .content-container {
    margin-top: 60px; /* Adjust based on mobile header height */
  }
  
  .main-content {
    padding: 0.5rem;
  }
}

/* Scrollbar Styling */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* Accessibility Improvements */
@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}

/* Focus Styles */
*:focus {
  outline: 2px solid #667eea;
  outline-offset: 2px;
}

/* Print Styles */
@media print {
  .sidebar-container,
  .toast-container,
  .global-loading-overlay {
    display: none !important;
  }
  
  .content-container {
    width: 100% !important;
  }
}
</style> 