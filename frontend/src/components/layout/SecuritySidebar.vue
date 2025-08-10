<template>
  <div class="security-sidebar" :class="{ 'sidebar-collapsed': isCollapsed }">
    <!-- Sidebar Header -->
    <div class="sidebar-header">
      <div class="d-flex align-items-center">
        <div class="logo-container me-2">
          <i class="bi bi-shield-check text-primary fs-3"></i>
        </div>
        <div v-if="!isCollapsed" class="app-title">
          <h5 class="mb-0">Security Center</h5>
          <small class="text-muted">AI-Powered Protection</small>
        </div>
      </div>
      <button
        class="btn btn-outline-secondary btn-sm ms-auto"
        @click="toggleSidebar"
        :title="isCollapsed ? 'Expand Sidebar' : 'Collapse Sidebar'"
      >
        <i :class="isCollapsed ? 'bi-chevron-right' : 'bi-chevron-left'"></i>
      </button>
    </div>

    <!-- Navigation Menu -->
    <nav class="sidebar-nav">
      <ul class="nav flex-column">
        <!-- Dashboard -->
        <li class="nav-item">
          <router-link
            to="/dashboard"
            class="nav-link"
            :class="{ active: isActiveRoute('/dashboard') }"
          >
            <i class="bi bi-speedometer2 nav-icon"></i>
            <span v-if="!isCollapsed" class="nav-text">Dashboard</span>
          </router-link>
        </li>

        <!-- Email Analysis -->
        <li class="nav-item">
          <router-link
            to="/analysis"
            class="nav-link"
            :class="{ active: isActiveRoute('/analysis') }"
          >
            <i class="bi bi-envelope-check nav-icon"></i>
            <span v-if="!isCollapsed" class="nav-text">Email Analysis</span>
          </router-link>
        </li>

        <!-- Security Management Section -->
        <li v-if="!isCollapsed" class="nav-section">
          <span class="nav-section-title">Security Management</span>
        </li>

        <!-- Blacklist (Security Analyst and above) -->
        <li v-if="canManageSecurity" class="nav-item">
          <router-link
            to="/blacklist"
            class="nav-link"
            :class="{ active: isActiveRoute('/blacklist') }"
          >
            <i class="bi bi-shield-x nav-icon"></i>
            <span v-if="!isCollapsed" class="nav-text">Blacklist</span>
            <span v-if="!isCollapsed && blacklistCount > 0" class="badge bg-danger ms-auto">
              {{ blacklistCount }}
            </span>
          </router-link>
        </li>

        <!-- Whitelist (Security Analyst and above) -->
        <li v-if="canManageSecurity" class="nav-item">
          <router-link
            to="/whitelist"
            class="nav-link"
            :class="{ active: isActiveRoute('/whitelist') }"
          >
            <i class="bi bi-shield-check nav-icon"></i>
            <span v-if="!isCollapsed" class="nav-text">Whitelist</span>
            <span v-if="!isCollapsed && whitelistCount > 0" class="badge bg-success ms-auto">
              {{ whitelistCount }}
            </span>
          </router-link>
        </li>

        <!-- User Appeals -->
        <li class="nav-item">
          <router-link
            to="/appeals"
            class="nav-link"
            :class="{ active: isActiveRoute('/appeals') }"
          >
            <i class="bi bi-flag nav-icon"></i>
            <span v-if="!isCollapsed" class="nav-text">My Appeals</span>
            <span v-if="!isCollapsed && userAppealsCount > 0" class="badge bg-warning ms-auto">
              {{ userAppealsCount }}
            </span>
          </router-link>
        </li>

        <!-- Admin Section (Admin Only) -->
        <template v-if="isAdmin">
          <li v-if="!isCollapsed" class="nav-section">
            <span class="nav-section-title">Administration</span>
          </li>

          <!-- Admin Panel -->
          <li class="nav-item">
            <router-link
              to="/admin"
              class="nav-link"
              :class="{ active: isActiveRoute('/admin') }"
            >
              <i class="bi bi-gear nav-icon"></i>
              <span v-if="!isCollapsed" class="nav-text">Admin Panel</span>
            </router-link>
          </li>

          <!-- User Management -->
          <li class="nav-item">
            <router-link
              to="/admin/users"
              class="nav-link"
              :class="{ active: isActiveRoute('/admin/users') }"
            >
              <i class="bi bi-people nav-icon"></i>
              <span v-if="!isCollapsed" class="nav-text">User Management</span>
            </router-link>
          </li>

          <!-- Appeal Management -->
          <li class="nav-item">
            <router-link
              to="/admin/appeals"
              class="nav-link"
              :class="{ active: isActiveRoute('/admin/appeals') }"
            >
              <i class="bi bi-clipboard-check nav-icon"></i>
              <span v-if="!isCollapsed" class="nav-text">Appeal Management</span>
              <span v-if="!isCollapsed && pendingAppealsCount > 0" class="badge bg-warning ms-auto">
                {{ pendingAppealsCount }}
              </span>
            </router-link>
          </li>

          <!-- Audit Logs -->
          <li class="nav-item">
            <router-link
              to="/admin/audit"
              class="nav-link"
              :class="{ active: isActiveRoute('/admin/audit') }"
            >
              <i class="bi bi-list-check nav-icon"></i>
              <span v-if="!isCollapsed" class="nav-text">Audit Logs</span>
            </router-link>
          </li>

          <!-- AI Models -->
          <li class="nav-item">
            <router-link
              to="/admin/models"
              class="nav-link"
              :class="{ active: isActiveRoute('/admin/models') }"
            >
              <i class="bi bi-cpu nav-icon"></i>
              <span v-if="!isCollapsed" class="nav-text">AI Models</span>
            </router-link>
          </li>
        </template>

        <!-- System Section -->
        <li v-if="!isCollapsed" class="nav-section">
          <span class="nav-section-title">System</span>
        </li>

        <!-- User Profile -->
        <li class="nav-item">
          <router-link
            to="/profile"
            class="nav-link"
            :class="{ active: isActiveRoute('/profile') }"
          >
            <i class="bi bi-person nav-icon"></i>
            <span v-if="!isCollapsed" class="nav-text">Profile</span>
          </router-link>
        </li>

        <!-- Help -->
        <li class="nav-item">
          <router-link
            to="/help"
            class="nav-link"
            :class="{ active: isActiveRoute('/help') }"
          >
            <i class="bi bi-question-circle nav-icon"></i>
            <span v-if="!isCollapsed" class="nav-text">Help & Support</span>
          </router-link>
        </li>
      </ul>
    </nav>

    <!-- Sidebar Footer -->
    <div class="sidebar-footer">
      <!-- System Status -->
      <div v-if="!isCollapsed" class="system-status mb-3">
        <div class="card bg-light">
          <div class="card-body p-2">
            <div class="d-flex align-items-center justify-content-between">
              <div class="d-flex align-items-center">
                <i class="bi bi-circle-fill text-success me-2" style="font-size: 0.5rem;"></i>
                <small class="text-muted">System Online</small>
              </div>
              <small class="text-muted">{{ currentTime }}</small>
            </div>
          </div>
        </div>
      </div>

      <!-- User Info -->
      <div class="user-info">
        <div class="d-flex align-items-center" :class="{ 'justify-content-center': isCollapsed }">
          <div class="user-avatar me-2">
            <i class="bi bi-person-circle text-primary fs-4"></i>
          </div>
          <div v-if="!isCollapsed" class="user-details flex-grow-1">
            <div class="user-name">{{ userName }}</div>
            <div class="user-role">{{ userRole }}</div>
          </div>
          <div class="user-actions">
            <div class="dropdown">
              <button
                class="btn btn-link text-muted p-0"
                type="button"
                data-bs-toggle="dropdown"
                :title="isCollapsed ? 'User Menu' : ''"
              >
                <i class="bi bi-three-dots-vertical"></i>
              </button>
              <ul class="dropdown-menu dropdown-menu-end">
                <li>
                  <router-link to="/profile" class="dropdown-item">
                    <i class="bi bi-person me-2"></i>Profile
                  </router-link>
                </li>
                <li>
                  <router-link to="/settings" class="dropdown-item">
                    <i class="bi bi-gear me-2"></i>Settings
                  </router-link>
                </li>
                <li><hr class="dropdown-divider"></li>
                <li>
                  <button class="dropdown-item" @click="handleLogout">
                    <i class="bi bi-box-arrow-right me-2"></i>Logout
                  </button>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import { useSecurityStore } from '@/stores/securityStore'

// Router and Stores
const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const securityStore = useSecurityStore()

// Sidebar state
const isCollapsed = ref(false)
const currentTime = ref('')

// Update time interval
let timeInterval: number

// Computed properties
const isAdmin = computed(() => authStore.isAdmin)
const canManageSecurity = computed(() => {
  const role = authStore.user?.role
  return role === 'security_analyst' || role === 'admin' || role === 'super_admin'
})
const userName = computed(() => authStore.user?.full_name || 'User')
const userRole = computed(() => authStore.user?.role || 'USER')
const blacklistCount = computed(() => securityStore.blacklist.length)
const whitelistCount = computed(() => securityStore.whitelist.length)
const userAppealsCount = computed(() => {
  // TODO: Get actual user appeals count from store
  return 0
})
const pendingAppealsCount = computed(() => {
  // TODO: Get actual pending appeals count from store
  return 3
})

// Methods
const toggleSidebar = (): void => {
  isCollapsed.value = !isCollapsed.value
  // Save preference to localStorage
  localStorage.setItem('sidebarCollapsed', isCollapsed.value.toString())
}

const isActiveRoute = (path: string): boolean => {
  return route.path.startsWith(path)
}

const updateCurrentTime = (): void => {
  currentTime.value = new Date().toLocaleTimeString('en-US', {
    hour: '2-digit',
    minute: '2-digit'
  })
}

const handleLogout = async (): Promise<void> => {
  try {
    await authStore.logout()
    router.push('/login')
  } catch (error) {
    console.error('Logout failed:', error)
  }
}

// Lifecycle
onMounted(() => {
  // Restore sidebar state from localStorage
  const savedState = localStorage.getItem('sidebarCollapsed')
  if (savedState !== null) {
    isCollapsed.value = savedState === 'true'
  }
  
  // Start time updates
  updateCurrentTime()
  timeInterval = setInterval(updateCurrentTime, 60000) // Update every minute
})

onUnmounted(() => {
  if (timeInterval) {
    clearInterval(timeInterval)
  }
})
</script>

<style scoped>
.security-sidebar {
  height: 100vh;
  background: linear-gradient(180deg, #ffffff 0%, #f8f9fa 100%);
  border-right: 1px solid #e9ecef;
  display: flex;
  flex-direction: column;
  transition: all 0.3s ease;
  width: 280px;
}

.sidebar-collapsed {
  width: 70px;
}

.sidebar-header {
  padding: 1rem;
  border-bottom: 1px solid #e9ecef;
  display: flex;
  align-items: center;
  min-height: 70px;
}

.logo-container {
  flex-shrink: 0;
}

.app-title h5 {
  font-weight: 600;
  color: #495057;
}

.sidebar-nav {
  flex: 1;
  padding: 1rem 0;
  overflow-y: auto;
}

.nav-item {
  margin-bottom: 0.25rem;
}

.nav-link {
  display: flex;
  align-items: center;
  padding: 0.75rem 1rem;
  color: #6c757d;
  text-decoration: none;
  border-radius: 0 25px 25px 0;
  margin-right: 1rem;
  transition: all 0.3s ease;
}

.nav-link:hover {
  background-color: #e9ecef;
  color: #495057;
  transform: translateX(5px);
}

.nav-link.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
}

.nav-icon {
  font-size: 1.2rem;
  width: 24px;
  text-align: center;
  margin-right: 0.75rem;
}

.sidebar-collapsed .nav-icon {
  margin-right: 0;
}

.nav-text {
  flex: 1;
}

.nav-section {
  padding: 0.5rem 1rem;
  margin-top: 1rem;
}

.nav-section-title {
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  color: #adb5bd;
  letter-spacing: 0.5px;
}

.sidebar-footer {
  padding: 1rem;
  border-top: 1px solid #e9ecef;
}

.system-status .card {
  border: 1px solid #e9ecef;
}

.user-info {
  background-color: #f8f9fa;
  border-radius: 0.5rem;
  padding: 0.75rem;
}

.user-name {
  font-weight: 600;
  font-size: 0.9rem;
  color: #495057;
}

.user-role {
  font-size: 0.75rem;
  color: #6c757d;
  text-transform: uppercase;
}

.badge {
  font-size: 0.7rem;
  padding: 0.25rem 0.5rem;
}

/* Responsive Design */
@media (max-width: 768px) {
  .security-sidebar {
    position: fixed;
    top: 0;
    left: 0;
    z-index: 1000;
    transform: translateX(-100%);
  }
  
  .security-sidebar.show {
    transform: translateX(0);
  }
}

/* Scrollbar Styling */
.sidebar-nav::-webkit-scrollbar {
  width: 4px;
}

.sidebar-nav::-webkit-scrollbar-track {
  background: transparent;
}

.sidebar-nav::-webkit-scrollbar-thumb {
  background: #e9ecef;
  border-radius: 2px;
}

.sidebar-nav::-webkit-scrollbar-thumb:hover {
  background: #dee2e6;
}
</style> 