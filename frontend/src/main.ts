/**
 * Main application entry point for Intelligent Security Center
 * Initializes Vue app with router, store, and global configurations
 */

import { createApp } from 'vue'
import { createPinia } from 'pinia'
import router from './router'
import App from './App.vue'

// Import Bootstrap CSS and JS
import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap-icons/font/bootstrap-icons.css'
import 'bootstrap/dist/js/bootstrap.bundle.min.js'

// Global error handler
window.addEventListener('unhandledrejection', (event) => {
  console.error('Unhandled Promise Rejection:', event.reason)
  // Show user-friendly error message
  if (window.showGlobalError) {
    window.showGlobalError('An unexpected error occurred. Please try again.')
  }
})

window.addEventListener('error', (event) => {
  console.error('Global JavaScript Error:', event.error)
  // Show user-friendly error message
  if (window.showGlobalError) {
    window.showGlobalError('A system error occurred. Please refresh the page.')
  }
})

// Create Pinia store
const pinia = createPinia()

// Create Vue application
const app = createApp(App)

// Configure global properties
app.config.globalProperties.$appName = 'Intelligent Security Center'
app.config.globalProperties.$appVersion = '1.0.0'

// Development configuration
if (import.meta.env.DEV) {
  app.config.globalProperties.$debug = true
  console.log('🛡️ Security Center - Development Mode')
  console.log('📊 Environment:', import.meta.env.MODE)
  console.log('🔗 API Base URL:', import.meta.env.VITE_API_BASE_URL)
} else {
  // Production configuration
  app.config.globalProperties.$debug = false
  app.config.errorHandler = (err, instance, info) => {
    console.error('Vue Error:', err)
    console.error('Component Info:', info)
    // Report to error tracking service in production
  }
}

// Global directive for auto-focus
app.directive('focus', {
  mounted(el) {
    el.focus()
  }
})

// Global directive for click outside
app.directive('click-outside', {
  beforeMount(el, binding) {
    el.clickOutsideEvent = (event: Event) => {
      if (!(el === event.target || el.contains(event.target as Node))) {
        binding.value(event)
      }
    }
    document.addEventListener('click', el.clickOutsideEvent)
  },
  unmounted(el) {
    document.removeEventListener('click', el.clickOutsideEvent)
  }
})

// Global mixin for common functionality
app.mixin({
  methods: {
    /**
     * Format date for display
     */
    formatDate(date: string | Date, options?: Intl.DateTimeFormatOptions): string {
      const dateObj = typeof date === 'string' ? new Date(date) : date
      return dateObj.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        ...options
      })
    },

    /**
     * Format date and time for display
     */
    formatDateTime(date: string | Date): string {
      const dateObj = typeof date === 'string' ? new Date(date) : date
      return dateObj.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    },

    /**
     * Format relative time (e.g., "2 hours ago")
     */
    formatRelativeTime(date: string | Date): string {
      const dateObj = typeof date === 'string' ? new Date(date) : date
      const now = new Date()
      const diffMs = now.getTime() - dateObj.getTime()
      const diffMins = Math.floor(diffMs / 60000)
      
      if (diffMins < 1) return 'Just now'
      if (diffMins < 60) return `${diffMins}m ago`
      if (diffMins < 1440) return `${Math.floor(diffMins / 60)}h ago`
      if (diffMins < 10080) return `${Math.floor(diffMins / 1440)}d ago`
      return this.formatDate(dateObj)
    },

    /**
     * Capitalize first letter of string
     */
    capitalize(str: string): string {
      return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase()
    },

    /**
     * Truncate text with ellipsis
     */
    truncate(text: string, length: number = 50): string {
      if (text.length <= length) return text
      return text.substring(0, length) + '...'
    },

    /**
     * Check if user has required role
     */
    hasRole(role: string): boolean {
      const authStore = this.$pinia.state.value.auth
      return authStore?.user?.role === role
    },

    /**
     * Check if user is admin
     */
    isAdmin(): boolean {
      return this.hasRole('ADMIN')
    },

    /**
     * Show success toast notification
     */
    showSuccess(message: string): void {
      if (window.showToast) {
        window.showToast('success', message)
      }
    },

    /**
     * Show error toast notification
     */
    showError(message: string): void {
      if (window.showToast) {
        window.showToast('error', message)
      }
    },

    /**
     * Show warning toast notification
     */
    showWarning(message: string): void {
      if (window.showToast) {
        window.showToast('warning', message)
      }
    },

    /**
     * Show info toast notification
     */
    showInfo(message: string): void {
      if (window.showToast) {
        window.showToast('info', message)
      }
    }
  }
})

// Install plugins
app.use(pinia)
app.use(router)

// Global component registration for commonly used components
// app.component('LoadingSpinner', LoadingSpinner)
// app.component('ConfirmDialog', ConfirmDialog)

// Mount application
app.mount('#app')

// Log application startup
console.log('🚀 Intelligent Security Center started successfully')
console.log('📱 Framework: Vue 3 + TypeScript')
console.log('🗂️ State Management: Pinia')
console.log('🧭 Routing: Vue Router 4')
console.log('🎨 UI Framework: Bootstrap 5')

// Service worker registration for PWA features (if needed)
if ('serviceWorker' in navigator && import.meta.env.PROD) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js')
      .then((registration) => {
        console.log('SW registered: ', registration)
      })
      .catch((registrationError) => {
        console.log('SW registration failed: ', registrationError)
      })
  })
}

// Performance monitoring (development only)
if (import.meta.env.DEV) {
  // Log initial performance metrics
  window.addEventListener('load', () => {
    setTimeout(() => {
      const perfData = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming
      console.log('⚡ Performance Metrics:')
      console.log(`  DOM Content Loaded: ${perfData.domContentLoadedEventEnd - perfData.domContentLoadedEventStart}ms`)
      console.log(`  Page Load Complete: ${perfData.loadEventEnd - perfData.loadEventStart}ms`)
      console.log(`  Total Load Time: ${perfData.loadEventEnd - perfData.fetchStart}ms`)
    }, 1000)
  })
}

// Export app instance for testing
export default app 