<template>
  <div class="unauthorized-view">
    <div class="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900 py-12 px-4 sm:px-6 lg:px-8">
      <div class="max-w-md w-full space-y-8 text-center">
        <!-- Error Icon -->
        <div class="mx-auto flex items-center justify-center h-24 w-24 rounded-full bg-red-100 dark:bg-red-900">
          <svg
            class="h-12 w-12 text-red-600 dark:text-red-400"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z"
            />
          </svg>
        </div>

        <!-- Error Message -->
        <div>
          <h1 class="text-4xl font-bold text-gray-900 dark:text-white mb-4">
            403
          </h1>
          <h2 class="text-2xl font-semibold text-gray-700 dark:text-gray-300 mb-4">
            Access Denied
          </h2>
          <p class="text-gray-600 dark:text-gray-400 mb-8">
            Sorry, you don't have permission to access this page. Please contact an administrator to get the appropriate permissions, or return to a page you have access to.
          </p>
        </div>

        <!-- User Info -->
        <div v-if="authStore.user" class="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-md">
          <h3 class="text-lg font-medium text-gray-900 dark:text-white mb-4">Current User Information</h3>
          <div class="space-y-2 text-sm">
            <div class="flex justify-between">
              <span class="text-gray-500 dark:text-gray-400">Email:</span>
              <span class="text-gray-900 dark:text-white">{{ authStore.user.email }}</span>
            </div>
            <div class="flex justify-between">
              <span class="text-gray-500 dark:text-gray-400">Role:</span>
              <span class="text-gray-900 dark:text-white">{{ getRoleDisplayName(authStore.user.role) }}</span>
            </div>
            <div class="flex justify-between">
              <span class="text-gray-500 dark:text-gray-400">Status:</span>
              <span class="text-green-600 dark:text-green-400">Active</span>
            </div>
          </div>
        </div>

        <!-- Action Buttons -->
        <div class="space-y-4">
          <div class="flex flex-col sm:flex-row gap-4 justify-center">
            <button
              @click="goBack"
              class="inline-flex items-center px-4 py-2 border border-gray-300 dark:border-gray-600 text-sm font-medium rounded-md text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-800 hover:bg-gray-50 dark:hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 transition-colors"
            >
              <svg class="mr-2 h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
              </svg>
              Go Back
            </button>
            
            <router-link
              to="/dashboard"
              class="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 transition-colors"
            >
              <svg class="mr-2 h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
              </svg>
              Go to Dashboard
            </router-link>
          </div>

          <!-- Contact Admin -->
          <div class="text-center">
            <p class="text-sm text-gray-500 dark:text-gray-400 mb-2">
              Need higher permissions?
            </p>
            <button
              @click="contactAdmin"
              class="text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300 text-sm font-medium transition-colors"
            >
              Contact Administrator
            </button>
          </div>
        </div>

        <!-- Permission Requirements -->
        <div class="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-4">
          <h4 class="text-sm font-medium text-blue-900 dark:text-blue-300 mb-2">
            Permission Levels
          </h4>
          <div class="text-xs text-blue-800 dark:text-blue-200 space-y-1">
            <p>• <strong>User</strong>: Email analysis, profile management, appeals</p>
            <p>• <strong>Security Analyst</strong>: Blacklist/whitelist management, security events</p>
            <p>• <strong>Administrator</strong>: User management, system configuration, audit logs</p>
            <p>• <strong>Super Administrator</strong>: All permissions</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

const router = useRouter()
const authStore = useAuthStore()

const goBack = () => {
  if (window.history.length > 1) {
    router.go(-1)
  } else {
    router.push('/dashboard')
  }
}

const contactAdmin = () => {
  // This could open a modal or redirect to a contact form
  alert('Please send an email to admin@security-center.com to request permission upgrade and explain your business requirements.')
}

const getRoleDisplayName = (role?: string) => {
  const roleNames: Record<string, string> = {
    'user': 'User',
    'security_analyst': 'Security Analyst',
    'admin': 'Administrator',
    'super_admin': 'Super Administrator'
  }
  return roleNames[role || ''] || role || 'Unknown'
}
</script>

<style scoped>
.unauthorized-view {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
}

.dark .unauthorized-view {
  background: linear-gradient(135deg, #1f2937 0%, #111827 100%);
}
</style>
