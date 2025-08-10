<template>
  <div class="security-dashboard">
    <!-- Dashboard Header -->
    <div class="dashboard-header mb-4">
      <div class="row align-items-center">
        <div class="col-md-8">
          <h1 class="h3 mb-1">
            <i class="bi bi-shield-check me-2 text-primary"></i>
            Security Dashboard
          </h1>
          <p class="text-muted mb-0">
            AI-powered phishing detection and security management center
          </p>
        </div>
        <div class="col-md-4 text-md-end">
          <div class="status-indicator">
            <span class="badge bg-success fs-6">
              <i class="bi bi-circle-fill me-1"></i>
              System Online
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- Quick Stats Cards -->
    <div class="stats-overview row mb-5">
      <div class="col-lg-3 col-md-6 mb-4">
        <div class="stat-card card h-100">
          <div class="card-body text-center">
            <div class="stat-icon mb-3">
              <i class="bi bi-envelope-check text-primary"></i>
            </div>
            <h3 class="stat-number text-primary">{{ stats.totalAnalyses }}</h3>
            <p class="stat-label text-muted mb-0">Emails Analyzed</p>
            <small class="text-success">
              <i class="bi bi-arrow-up"></i>
              +12% this week
            </small>
          </div>
        </div>
      </div>
      
      <div class="col-lg-3 col-md-6 mb-4">
        <div class="stat-card card h-100">
          <div class="card-body text-center">
            <div class="stat-icon mb-3">
              <i class="bi bi-shield-x text-danger"></i>
            </div>
            <h3 class="stat-number text-danger">{{ stats.threatsBlocked }}</h3>
            <p class="stat-label text-muted mb-0">Threats Blocked</p>
            <small class="text-danger">
              <i class="bi bi-arrow-up"></i>
              +8% this week
            </small>
          </div>
        </div>
      </div>
      
      <div class="col-lg-3 col-md-6 mb-4">
        <div class="stat-card card h-100">
          <div class="card-body text-center">
            <div class="stat-icon mb-3">
              <i class="bi bi-check-circle text-success"></i>
            </div>
            <h3 class="stat-number text-success">{{ stats.accuracyRate }}%</h3>
            <p class="stat-label text-muted mb-0">Detection Accuracy</p>
            <small class="text-success">
              <i class="bi bi-arrow-up"></i>
              +2.1% this month
            </small>
          </div>
        </div>
      </div>
      
      <div class="col-lg-3 col-md-6 mb-4">
        <div class="stat-card card h-100">
          <div class="card-body text-center">
            <div class="stat-icon mb-3">
              <i class="bi bi-clock text-info"></i>
            </div>
            <h3 class="stat-number text-info">{{ stats.avgResponseTime }}ms</h3>
            <p class="stat-label text-muted mb-0">Avg Response Time</p>
            <small class="text-success">
              <i class="bi bi-arrow-down"></i>
              -15ms improved
            </small>
          </div>
        </div>
      </div>
    </div>

    <!-- Main Content Area -->
    <div class="main-content row">
      <!-- Email Analysis Section -->
      <div class="col-lg-8 mb-4">
        <div class="analysis-section">
          <EmailAnalyzer />
        </div>
      </div>

      <!-- Quick Access Sidebar -->
      <div class="col-lg-4 mb-4">
        <div class="quick-access-section">
          <!-- Recent Analysis Results -->
          <div class="card mb-4">
            <div class="card-header">
              <h5 class="card-title mb-0">
                <i class="bi bi-clock-history me-2"></i>
                Recent Analysis
              </h5>
            </div>
            <div class="card-body">
              <div v-if="recentAnalyses.length === 0" class="text-center text-muted py-3">
                <i class="bi bi-inbox" style="font-size: 2rem;"></i>
                <p class="mb-0 mt-2">No recent analyses</p>
              </div>
              <div v-else class="recent-analyses">
                <div
                  v-for="analysis in recentAnalyses"
                  :key="analysis.id"
                  class="analysis-item d-flex align-items-center justify-content-between mb-3 p-2 rounded"
                  :class="analysis.is_phishing ? 'bg-danger-subtle' : 'bg-success-subtle'"
                >
                  <div class="analysis-info">
                    <div class="d-flex align-items-center mb-1">
                      <i
                        :class="analysis.is_phishing ? 'bi-shield-x text-danger' : 'bi-shield-check text-success'"
                        class="me-2"
                      ></i>
                      <span class="badge" :class="analysis.is_phishing ? 'bg-danger' : 'bg-success'">
                        {{ analysis.risk_level }}
                      </span>
                    </div>
                    <small class="text-muted">
                      {{ formatTime(analysis.timestamp) }}
                    </small>
                  </div>
                  <div class="analysis-actions">
                    <button
                      class="btn btn-sm btn-outline-primary"
                      @click="viewAnalysisDetails(analysis)"
                      title="View Details"
                    >
                      <i class="bi bi-eye"></i>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Quick Access Modules -->
          <div class="card">
            <div class="card-header">
              <h5 class="card-title mb-0">
                <i class="bi bi-grid-3x3-gap me-2"></i>
                Quick Access
              </h5>
            </div>
            <div class="card-body">
              <div class="quick-modules row g-2">
                <div class="col-6">
                  <router-link
                    to="/blacklist"
                    class="module-card card text-center text-decoration-none h-100"
                  >
                    <div class="card-body">
                      <i class="bi bi-shield-x text-danger mb-2" style="font-size: 2rem;"></i>
                      <h6 class="card-title">Blacklist</h6>
                      <small class="text-muted">{{ blacklistCount }} entries</small>
                    </div>
                  </router-link>
                </div>
                
                <div class="col-6">
                  <router-link
                    to="/whitelist"
                    class="module-card card text-center text-decoration-none h-100"
                  >
                    <div class="card-body">
                      <i class="bi bi-shield-check text-success mb-2" style="font-size: 2rem;"></i>
                      <h6 class="card-title">Whitelist</h6>
                      <small class="text-muted">{{ whitelistCount }} entries</small>
                    </div>
                  </router-link>
                </div>
                
                <div class="col-6">
                  <router-link
                    to="/appeals"
                    class="module-card card text-center text-decoration-none h-100"
                  >
                    <div class="card-body">
                      <i class="bi bi-flag text-warning mb-2" style="font-size: 2rem;"></i>
                      <h6 class="card-title">Appeals</h6>
                      <small class="text-muted">{{ pendingAppeals }} pending</small>
                    </div>
                  </router-link>
                </div>
                
                <div class="col-6" v-if="isAdmin">
                  <router-link
                    to="/admin"
                    class="module-card card text-center text-decoration-none h-100"
                  >
                    <div class="card-body">
                      <i class="bi bi-gear text-primary mb-2" style="font-size: 2rem;"></i>
                      <h6 class="card-title">Admin</h6>
                      <small class="text-muted">System management</small>
                    </div>
                  </router-link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- System Status Footer -->
    <div class="system-status-footer mt-5">
      <div class="card">
        <div class="card-body">
          <div class="row align-items-center">
            <div class="col-md-6">
              <div class="d-flex align-items-center">
                <i class="bi bi-cpu me-2 text-info"></i>
                <span class="me-3">
                  <strong>AI Models:</strong>
                  <span class="badge bg-success ms-1">Online</span>
                </span>
                <i class="bi bi-database me-2 text-info"></i>
                <span>
                  <strong>Database:</strong>
                  <span class="badge bg-success ms-1">Connected</span>
                </span>
              </div>
            </div>
            <div class="col-md-6 text-md-end">
              <small class="text-muted">
                Last updated: {{ lastUpdated }}
              </small>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import { useSecurityStore } from '@/stores/securityStore'
import EmailAnalyzer from '@/components/security/EmailAnalyzer.vue'
import type { EmailAnalysisResponse } from '@/types/security'

// Router and Stores
const router = useRouter()
const authStore = useAuthStore()
const securityStore = useSecurityStore()

// Dashboard statistics
const stats = ref({
  totalAnalyses: 1247,
  threatsBlocked: 89,
  accuracyRate: 98.5,
  avgResponseTime: 234
})

// Computed properties
const isAdmin = computed(() => authStore.isAdmin)
const recentAnalyses = computed(() => securityStore.analysisHistory.slice(0, 5))
const blacklistCount = computed(() => securityStore.blacklist.length)
const whitelistCount = computed(() => securityStore.whitelist.length)
const pendingAppeals = computed(() => {
  // TODO: Get actual pending appeals count from store
  return 3
})
const lastUpdated = computed(() => {
  return new Date().toLocaleTimeString()
})

// Methods
const loadDashboardData = async (): Promise<void> => {
  try {
    // Load basic security data
    await Promise.all([
      securityStore.fetchBlacklist({ page: 1, page_size: 10 }),
      securityStore.fetchWhitelist({ page: 1, page_size: 10 }),
      securityStore.fetchAnalysisHistory({ page: 1, page_size: 5 })
    ])
  } catch (error) {
    console.error('Failed to load dashboard data:', error)
  }
}

const viewAnalysisDetails = (analysis: EmailAnalysisResponse): void => {
  // TODO: Implement analysis details view
  console.log('Viewing analysis details:', analysis)
}

const formatTime = (timestamp: string): string => {
  const date = new Date(timestamp)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffMins = Math.floor(diffMs / 60000)
  
  if (diffMins < 1) return 'Just now'
  if (diffMins < 60) return `${diffMins}m ago`
  if (diffMins < 1440) return `${Math.floor(diffMins / 60)}h ago`
  return date.toLocaleDateString()
}

// Lifecycle
onMounted(() => {
  loadDashboardData()
})
</script>

<style scoped>
.security-dashboard {
  padding: 1rem;
  max-width: 1400px;
  margin: 0 auto;
}

.stat-card {
  border: none;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 16px rgba(0,0,0,0.15);
}

.stat-icon i {
  font-size: 3rem;
}

.stat-number {
  font-size: 2.5rem;
  font-weight: 700;
  margin: 0;
}

.stat-label {
  font-size: 0.9rem;
  font-weight: 500;
}

.analysis-section .card {
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  border: none;
}

.quick-access-section .card {
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  border: none;
}

.module-card {
  transition: all 0.3s ease;
  border: 1px solid #e9ecef;
  color: inherit;
}

.module-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  color: inherit;
  text-decoration: none;
}

.analysis-item {
  border: 1px solid transparent;
  transition: all 0.2s ease;
}

.analysis-item:hover {
  border-color: #dee2e6;
  background-color: #f8f9fa !important;
}

.system-status-footer .card {
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border: none;
}

.dashboard-header {
  padding-bottom: 1rem;
  border-bottom: 2px solid #e9ecef;
}

.status-indicator .badge {
  padding: 0.5rem 1rem;
  font-size: 0.9rem;
}

@media (max-width: 768px) {
  .security-dashboard {
    padding: 0.5rem;
  }
  
  .stat-number {
    font-size: 2rem;
  }
  
  .stat-icon i {
    font-size: 2.5rem;
  }
}
</style> 