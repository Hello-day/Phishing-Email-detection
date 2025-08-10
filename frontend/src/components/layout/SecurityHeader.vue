<template>
  <header class="security-header">
    <div class="header-container">
      <!-- Left side - Breadcrumb & Page Info -->
      <div class="header-left">
        <div class="breadcrumb-container">
          <nav aria-label="breadcrumb">
            <ol class="breadcrumb mb-0">
              <li class="breadcrumb-item">
                <router-link to="/dashboard" class="text-decoration-none">
                  <i class="bi bi-house me-1"></i>
                  Dashboard
                </router-link>
              </li>
              <li 
                v-if="currentBreadcrumb"
                class="breadcrumb-item active"
                aria-current="page"
              >
                {{ currentBreadcrumb }}
              </li>
            </ol>
          </nav>
        </div>
        <h1 class="page-title mb-0">{{ pageTitle }}</h1>
      </div>

      <!-- Right side - User Actions & System Status -->
      <div class="header-right">
        <!-- System Status Indicators -->
        <div class="system-status d-none d-md-flex">
          <div class="status-item me-3">
            <span class="status-indicator">
              <i class="bi bi-cpu text-success me-1"></i>
              <small class="text-muted">AI Models</small>
            </span>
          </div>
          <div class="status-item me-3">
            <span class="status-indicator">
              <i class="bi bi-database text-success me-1"></i>
              <small class="text-muted">Database</small>
            </span>
          </div>
        </div>

        <!-- Quick Actions -->
        <div class="quick-actions d-flex align-items-center">
          <!-- Emergency Stop Button (Admin Only) -->
          <button
            v-if="isAdmin"
            class="btn btn-outline-danger btn-sm me-2"
            title="Emergency System Stop"
            @click="showEmergencyDialog = true"
          >
            <i class="bi bi-stop-circle"></i>
          </button>

          <!-- Notifications -->
          <div class="dropdown me-2">
            <button
              class="btn btn-outline-secondary btn-sm position-relative"
              type="button"
              data-bs-toggle="dropdown"
              title="Notifications"
            >
              <i class="bi bi-bell"></i>
              <span 
                v-if="notificationCount > 0"
                class="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-danger"
              >
                {{ notificationCount }}
              </span>
            </button>
            <ul class="dropdown-menu dropdown-menu-end notification-dropdown">
              <li class="dropdown-header d-flex justify-content-between align-items-center">
                <span>Notifications</span>
                <small class="text-muted">{{ notificationCount }} new</small>
              </li>
              <li><hr class="dropdown-divider"></li>
              
              <div v-if="notifications.length === 0" class="dropdown-item-text text-center text-muted">
                No new notifications
              </div>
              
              <li v-for="notification in notifications" :key="notification.id">
                <div class="dropdown-item notification-item">
                  <div class="d-flex align-items-start">
                    <i :class="getNotificationIcon(notification.type)" class="me-2 mt-1"></i>
                    <div class="flex-grow-1">
                      <div class="notification-title">{{ notification.title }}</div>
                      <small class="text-muted">{{ formatTime(notification.timestamp) }}</small>
                    </div>
                  </div>
                </div>
              </li>
              
              <li v-if="notifications.length > 0"><hr class="dropdown-divider"></li>
              <li>
                <button class="dropdown-item text-center" @click="markAllAsRead">
                  Mark all as read
                </button>
              </li>
            </ul>
          </div>

          <!-- Settings Menu -->
          <div class="dropdown me-2">
            <button
              class="btn btn-outline-secondary btn-sm"
              type="button"
              data-bs-toggle="dropdown"
              title="Settings"
            >
              <i class="bi bi-gear"></i>
            </button>
            <ul class="dropdown-menu dropdown-menu-end">
              <li>
                <router-link to="/profile" class="dropdown-item">
                  <i class="bi bi-person me-2"></i>Profile
                </router-link>
              </li>
              <li>
                <router-link to="/settings" class="dropdown-item">
                  <i class="bi bi-sliders me-2"></i>Settings
                </router-link>
              </li>
              <li v-if="isAdmin">
                <router-link to="/admin" class="dropdown-item">
                  <i class="bi bi-shield-check me-2"></i>Admin Panel
                </router-link>
              </li>
              <li><hr class="dropdown-divider"></li>
              <li>
                <router-link to="/help" class="dropdown-item">
                  <i class="bi bi-question-circle me-2"></i>Help & Support
                </router-link>
              </li>
            </ul>
          </div>

          <!-- User Profile Menu -->
          <div class="dropdown">
            <button
              class="btn btn-outline-primary btn-sm user-menu-btn"
              type="button"
              data-bs-toggle="dropdown"
            >
              <i class="bi bi-person-circle me-1"></i>
              <span class="d-none d-sm-inline">{{ userName }}</span>
              <i class="bi bi-chevron-down ms-1"></i>
            </button>
            <ul class="dropdown-menu dropdown-menu-end">
              <li class="dropdown-header">
                <div class="user-info">
                  <div class="user-name">{{ userFullName }}</div>
                  <small class="user-role text-muted">{{ userRole }}</small>
                </div>
              </li>
              <li><hr class="dropdown-divider"></li>
              <li>
                <router-link to="/profile" class="dropdown-item">
                  <i class="bi bi-person me-2"></i>My Profile
                </router-link>
              </li>
              <li>
                <router-link to="/appeals" class="dropdown-item">
                  <i class="bi bi-flag me-2"></i>My Appeals
                  <span 
                    v-if="userAppealsCount > 0"
                    class="badge bg-warning ms-2"
                  >
                    {{ userAppealsCount }}
                  </span>
                </router-link>
              </li>
              <li><hr class="dropdown-divider"></li>
              <li>
                <button class="dropdown-item text-danger" @click="handleLogout">
                  <i class="bi bi-box-arrow-right me-2"></i>Sign Out
                </button>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>

    <!-- Emergency Stop Confirmation Modal -->
    <div
      v-if="showEmergencyDialog"
      class="modal fade show d-block"
      tabindex="-1"
      style="background-color: rgba(0,0,0,0.5);"
    >
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-danger text-white">
            <h5 class="modal-title">
              <i class="bi bi-exclamation-triangle me-2"></i>
              Emergency System Stop
            </h5>
            <button
              type="button"
              class="btn-close btn-close-white"
              @click="showEmergencyDialog = false"
            ></button>
          </div>
          <div class="modal-body">
            <p class="mb-3">
              <strong>Warning:</strong> This will immediately stop all AI analysis operations and put the system in maintenance mode.
            </p>
            <p class="mb-3">
              This action should only be used in emergency situations and will affect all users.
            </p>
            <div class="form-check">
              <input
                id="confirmEmergency"
                v-model="emergencyConfirmed"
                class="form-check-input"
                type="checkbox"
              >
              <label class="form-check-label" for="confirmEmergency">
                I understand the consequences and want to proceed
              </label>
            </div>
          </div>
          <div class="modal-footer">
            <button
              type="button"
              class="btn btn-secondary"
              @click="showEmergencyDialog = false"
            >
              Cancel
            </button>
            <button
              type="button"
              class="btn btn-danger"
              :disabled="!emergencyConfirmed"
              @click="executeEmergencyStop"
            >
              <i class="bi bi-stop-circle me-1"></i>
              Emergency Stop
            </button>
          </div>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

// Router and Store
const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

// Reactive state
const showEmergencyDialog = ref(false)
const emergencyConfirmed = ref(false)

// Mock notifications (replace with real data from store)
const notifications = ref([
  {
    id: 1,
    type: 'warning',
    title: 'High-risk email detected',
    timestamp: new Date(Date.now() - 300000) // 5 minutes ago
  },
  {
    id: 2,
    type: 'info',
    title: 'System maintenance scheduled',
    timestamp: new Date(Date.now() - 600000) // 10 minutes ago
  },
  {
    id: 3,
    type: 'success',
    title: 'Appeal approved',
    timestamp: new Date(Date.now() - 1800000) // 30 minutes ago
  }
])

// Computed properties
const isAdmin = computed(() => authStore.isAdmin)
const userName = computed(() => authStore.user?.username || 'User')
const userFullName = computed(() => authStore.user?.full_name || 'User')
const userRole = computed(() => authStore.user?.role || 'USER')
const notificationCount = computed(() => notifications.value.length)
const userAppealsCount = computed(() => {
  // TODO: Get from appeals store
  return 2
})

const pageTitle = computed(() => {
  const routeNames: Record<string, string> = {
    'Dashboard': 'Security Dashboard',
    'EmailAnalysis': 'Email Analysis',
    'Blacklist': 'Blacklist Management',
    'Whitelist': 'Whitelist Management',
    'Appeals': 'My Appeals',
    'Profile': 'User Profile',
    'Settings': 'Settings',
    'AdminPanel': 'Admin Panel',
    'AdminAppeals': 'Appeal Management',
    'AdminAudit': 'Audit Logs',
    'AdminModels': 'AI Model Management',
    'AdminUsers': 'User Management',
    'Help': 'Help & Support'
  }
  return routeNames[route.name as string] || 'Security Center'
})

const currentBreadcrumb = computed(() => {
  if (route.name === 'Dashboard') return null
  
  const breadcrumbs: Record<string, string> = {
    'EmailAnalysis': 'Email Analysis',
    'Blacklist': 'Security Management',
    'Whitelist': 'Security Management',
    'Appeals': 'User Appeals',
    'Profile': 'Account',
    'Settings': 'Account',
    'AdminPanel': 'Administration',
    'AdminAppeals': 'Administration',
    'AdminAudit': 'Administration',
    'AdminModels': 'Administration',
    'AdminUsers': 'Administration',
    'Help': 'Support'
  }
  return breadcrumbs[route.name as string] || null
})

// Methods
const handleLogout = async (): Promise<void> => {
  try {
    await authStore.logout()
    router.push('/login')
  } catch (error) {
    console.error('Logout failed:', error)
  }
}

const markAllAsRead = (): void => {
  notifications.value = []
}

const executeEmergencyStop = (): void => {
  if (!emergencyConfirmed.value) return
  
  // TODO: Implement emergency stop functionality
  console.log('Emergency stop executed')
  showEmergencyDialog.value = false
  emergencyConfirmed.value = false
  
  // Show confirmation
  if (window.showToast) {
    window.showToast('warning', 'Emergency stop activated. System is now in maintenance mode.')
  }
}

const getNotificationIcon = (type: string): string => {
  const icons = {
    success: 'bi bi-check-circle-fill text-success',
    warning: 'bi bi-exclamation-triangle-fill text-warning',
    error: 'bi bi-exclamation-circle-fill text-danger',
    info: 'bi bi-info-circle-fill text-info'
  }
  return icons[type as keyof typeof icons] || 'bi-bell'
}

const formatTime = (timestamp: Date): string => {
  const now = new Date()
  const diffMs = now.getTime() - timestamp.getTime()
  const diffMins = Math.floor(diffMs / 60000)
  
  if (diffMins < 1) return 'Just now'
  if (diffMins < 60) return `${diffMins}m ago`
  if (diffMins < 1440) return `${Math.floor(diffMins / 60)}h ago`
  return timestamp.toLocaleDateString()
}
</script>

<style scoped>
.security-header {
  background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
  border-bottom: 1px solid #e9ecef;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
  z-index: 1000;
}

.header-container {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 1.5rem;
  max-width: none;
}

.header-left {
  flex: 1;
}

.breadcrumb {
  font-size: 0.875rem;
  margin-bottom: 0.5rem;
}

.breadcrumb-item a {
  color: #6c757d;
  text-decoration: none;
}

.breadcrumb-item a:hover {
  color: #495057;
}

.page-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #495057;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.system-status {
  padding: 0.5rem 1rem;
  background-color: #f8f9fa;
  border-radius: 0.5rem;
  border: 1px solid #e9ecef;
}

.status-item {
  font-size: 0.875rem;
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 0.25rem;
}

.quick-actions {
  gap: 0.5rem;
}

.user-menu-btn {
  min-width: 120px;
  text-align: left;
}

.notification-dropdown {
  width: 300px;
  max-height: 400px;
  overflow-y: auto;
}

.notification-item {
  padding: 0.75rem 1rem;
  border-bottom: 1px solid #f8f9fa;
}

.notification-item:hover {
  background-color: #f8f9fa;
}

.notification-title {
  font-weight: 500;
  font-size: 0.875rem;
  line-height: 1.3;
}

.user-info {
  text-align: center;
  padding: 0.5rem;
}

.user-name {
  font-weight: 600;
  color: #495057;
}

.user-role {
  text-transform: uppercase;
  font-size: 0.75rem;
  letter-spacing: 0.5px;
}

.modal.show {
  display: block !important;
}

/* Responsive Design */
@media (max-width: 768px) {
  .header-container {
    padding: 0.75rem 1rem;
    flex-direction: column;
    gap: 1rem;
  }
  
  .header-left {
    text-align: center;
  }
  
  .page-title {
    font-size: 1.25rem;
  }
  
  .system-status {
    display: none !important;
  }
  
  .quick-actions {
    flex-wrap: wrap;
    justify-content: center;
  }
}

@media (max-width: 576px) {
  .breadcrumb {
    font-size: 0.75rem;
  }
  
  .page-title {
    font-size: 1.125rem;
  }
  
  .user-menu-btn {
    min-width: auto;
  }
  
  .user-menu-btn .d-none {
    display: none !important;
  }
}
</style> 