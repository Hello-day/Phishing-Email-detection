<template>
  <div class="blacklist-table">
    <!-- Header Section -->
    <div class="table-header mb-4">
      <div class="row align-items-center">
        <div class="col-md-6">
          <h3 class="h4 mb-0">
            <i class="bi bi-shield-x me-2 text-danger"></i>
            Security Blacklist
          </h3>
          <p class="text-muted mb-0">
            Domains and IPs blocked by AI threat detection with Chain-of-Thought analysis
          </p>
        </div>
        <div class="col-md-6 text-md-end">
          <button
            v-if="isAdmin"
            class="btn btn-outline-danger"
            @click="showAddForm = true"
          >
            <i class="bi bi-plus-circle me-1"></i>
            Add Entry
          </button>
        </div>
      </div>
    </div>

    <!-- Filters and Search -->
    <div class="filters-section card mb-4">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-4">
            <label class="form-label">Search</label>
            <div class="input-group">
              <span class="input-group-text">
                <i class="bi bi-search"></i>
              </span>
              <input
                v-model="searchQuery"
                type="text"
                class="form-control"
                placeholder="Search domains or IPs..."
                @input="debouncedSearch"
              >
            </div>
          </div>
          <div class="col-md-3">
            <label class="form-label">Threat Level</label>
            <select v-model="selectedThreatLevel" class="form-select" @change="applyFilters">
              <option value="">All Levels</option>
              <option value="critical">Critical</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
            </select>
          </div>
          <div class="col-md-3">
            <label class="form-label">Sort By</label>
            <select v-model="sortBy" class="form-select" @change="applySorting">
              <option value="last_updated">Last Updated</option>
              <option value="attack_count">Attack Count</option>
              <option value="threat_level">Threat Level</option>
              <option value="domain">Domain</option>
            </select>
          </div>
          <div class="col-md-2">
            <label class="form-label">Order</label>
            <select v-model="sortOrder" class="form-select" @change="applySorting">
              <option value="desc">Descending</option>
              <option value="asc">Ascending</option>
            </select>
          </div>
        </div>
      </div>
    </div>

    <!-- Statistics Cards -->
    <div class="stats-cards row mb-4">
      <div class="col-lg-3 col-md-6 mb-3">
        <div class="card text-center">
          <div class="card-body">
            <h5 class="card-title text-danger">{{ totalEntries }}</h5>
            <p class="card-text text-muted">Total Blocked</p>
          </div>
        </div>
      </div>
      <div class="col-lg-3 col-md-6 mb-3">
        <div class="card text-center">
          <div class="card-body">
            <h5 class="card-title text-danger">{{ criticalThreats }}</h5>
            <p class="card-text text-muted">Critical Threats</p>
          </div>
        </div>
      </div>
      <div class="col-lg-3 col-md-6 mb-3">
        <div class="card text-center">
          <div class="card-body">
            <h5 class="card-title text-warning">{{ highThreats }}</h5>
            <p class="card-text text-muted">High Risk</p>
          </div>
        </div>
      </div>
      <div class="col-lg-3 col-md-6 mb-3">
        <div class="card text-center">
          <div class="card-body">
            <h5 class="card-title text-info">{{ totalAttacks }}</h5>
            <p class="card-text text-muted">Total Attacks</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Blacklist Table -->
    <div class="table-container card">
      <div class="card-header">
        <h5 class="card-title mb-0">
          Threat Entries ({{ blacklistEntries.length }})
        </h5>
      </div>
      <div class="card-body p-0">
        <div v-if="isLoading" class="text-center p-4">
          <div class="spinner-border text-primary" role="status">
            <span class="visually-hidden">Loading...</span>
          </div>
          <p class="mt-2 text-muted">Loading blacklist entries...</p>
        </div>

        <div v-else-if="blacklistEntries.length === 0" class="text-center p-4">
          <i class="bi bi-shield-check text-success" style="font-size: 3rem;"></i>
          <h5 class="mt-3">No Threats Found</h5>
          <p class="text-muted">No blacklist entries match your current filters.</p>
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover mb-0">
            <thead class="table-dark">
              <tr>
                <th scope="col">Domain/IP</th>
                <th scope="col">Threat Level</th>
                <th scope="col">Attack Count</th>
                <th scope="col">First Detected</th>
                <th scope="col">Source</th>
                <th scope="col">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="entry in blacklistEntries"
                :key="entry.id"
                class="table-row"
                @click="showThreatInfo(entry)"
                style="cursor: pointer;"
              >
                <td>
                  <div class="domain-cell">
                    <strong>{{ entry.domain }}</strong>
                    <small v-if="entry.ip_address" class="text-muted d-block">
                      {{ entry.ip_address }}
                    </small>
                  </div>
                </td>
                <td>
                  <span class="badge" :class="getThreatLevelClass(entry.threat_level)">
                    <i :class="getThreatLevelIcon(entry.threat_level)" class="me-1"></i>
                    {{ entry.threat_level.toUpperCase() }}
                  </span>
                </td>
                <td>
                  <span class="badge bg-secondary">
                    {{ entry.attack_count }}
                  </span>
                </td>
                <td>
                  <small class="text-muted">
                    {{ formatDate(entry.first_detected) }}
                  </small>
                </td>
                <td>
                  <small class="badge" :class="getSourceBadgeClass(entry.added_by)">
                    {{ getSourceLabel(entry.added_by) }}
                  </small>
                </td>
                <td @click.stop>
                  <div class="action-buttons">
                    <button
                      class="btn btn-sm btn-outline-info me-1"
                      @click="showThreatInfo(entry)"
                      title="View Details"
                    >
                      <i class="bi bi-info-circle"></i>
                    </button>
                    <button
                      v-if="isAdmin"
                      class="btn btn-sm btn-outline-danger"
                      @click="confirmDelete(entry)"
                      title="Delete Entry"
                    >
                      <i class="bi bi-trash"></i>
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Pagination -->
    <nav v-if="totalPages > 1" class="mt-4">
      <ul class="pagination justify-content-center">
        <li class="page-item" :class="{ disabled: currentPage === 1 }">
          <button class="page-link" @click="changePage(currentPage - 1)">
            <i class="bi bi-chevron-left"></i>
          </button>
        </li>
        <li
          v-for="page in visiblePages"
          :key="page"
          class="page-item"
          :class="{ active: page === currentPage }"
        >
          <button class="page-link" @click="changePage(page)">
            {{ page }}
          </button>
        </li>
        <li class="page-item" :class="{ disabled: currentPage === totalPages }">
          <button class="page-link" @click="changePage(currentPage + 1)">
            <i class="bi bi-chevron-right"></i>
          </button>
        </li>
      </ul>
    </nav>

    <!-- Threat Info Modal -->
    <ThreatInfoCard
      v-if="selectedThreat"
      :threat="selectedThreat"
      @close="selectedThreat = null"
    />

    <!-- Add Entry Modal -->
    <div
      v-if="showAddForm"
      class="modal fade show d-block"
      tabindex="-1"
      style="background-color: rgba(0,0,0,0.5);"
    >
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Add Blacklist Entry</h5>
            <button
              type="button"
              class="btn-close"
              @click="showAddForm = false"
            ></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="addEntry">
              <div class="mb-3">
                <label class="form-label">Domain</label>
                <input
                  v-model="newEntry.domain"
                  type="text"
                  class="form-control"
                  placeholder="example.com"
                  required
                >
              </div>
              <div class="mb-3">
                <label class="form-label">IP Address (Optional)</label>
                <input
                  v-model="newEntry.ip_address"
                  type="text"
                  class="form-control"
                  placeholder="192.168.1.1"
                >
              </div>
              <div class="mb-3">
                <label class="form-label">Threat Level</label>
                <select v-model="newEntry.threat_level" class="form-select" required>
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                  <option value="critical">Critical</option>
                </select>
              </div>
              <div class="mb-3">
                <label class="form-label">Reason</label>
                <textarea
                  v-model="newEntry.reason"
                  class="form-control"
                  rows="3"
                  placeholder="Reason for blacklisting..."
                  required
                ></textarea>
              </div>
            </form>
          </div>
          <div class="modal-footer">
            <button
              type="button"
              class="btn btn-secondary"
              @click="showAddForm = false"
            >
              Cancel
            </button>
            <button
              type="button"
              class="btn btn-danger"
              @click="addEntry"
              :disabled="!isValidEntry"
            >
              Add to Blacklist
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Error Display -->
    <div v-if="error" class="alert alert-danger mt-4">
      <i class="bi bi-exclamation-triangle me-2"></i>
      {{ error }}
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useSecurityStore } from '@/stores/securityStore'
import { useAuthStore } from '@/stores/authStore'
import ThreatInfoCard from './ThreatInfoCard.vue'
import type { ThreatEntry, BlacklistAddRequest, ThreatLevel } from '@/types/security'
import { debounce } from 'lodash-es'

// Stores
const securityStore = useSecurityStore()
const authStore = useAuthStore()

// Reactive state
const searchQuery = ref('')
const selectedThreatLevel = ref<string>('')
const sortBy = ref('last_updated')
const sortOrder = ref<'asc' | 'desc'>('desc')
const selectedThreat = ref<ThreatEntry | null>(null)
const showAddForm = ref(false)
const newEntry = ref<BlacklistAddRequest>({
  domain: '',
  ip_address: '',
  threat_level: 'medium' as ThreatLevel,
  reason: '',
  ai_analysis_summary: ''
})

// Computed properties
const isAdmin = computed(() => authStore.isAdmin)
const isLoading = computed(() => securityStore.isLoading)
const error = computed(() => securityStore.error)
const blacklistEntries = computed(() => securityStore.blacklist)
const currentPage = computed(() => securityStore.blacklistPagination.page)
const pageSize = computed(() => securityStore.blacklistPagination.page_size)
const totalCount = computed(() => securityStore.blacklistPagination.total_count)
const totalPages = computed(() => Math.ceil(totalCount.value / pageSize.value))

const totalEntries = computed(() => blacklistEntries.value.length)
const criticalThreats = computed(() => 
  blacklistEntries.value.filter(entry => entry.threat_level === 'critical').length
)
const highThreats = computed(() => 
  blacklistEntries.value.filter(entry => entry.threat_level === 'high').length
)
const totalAttacks = computed(() => 
  blacklistEntries.value.reduce((sum, entry) => sum + entry.attack_count, 0)
)

const visiblePages = computed(() => {
  const pages = []
  const start = Math.max(1, currentPage.value - 2)
  const end = Math.min(totalPages.value, currentPage.value + 2)
  
  for (let i = start; i <= end; i++) {
    pages.push(i)
  }
  return pages
})

const isValidEntry = computed(() => {
  return newEntry.value.domain.trim() && 
         newEntry.value.threat_level && 
         newEntry.value.reason.trim()
})

// Methods
const loadBlacklist = async (): Promise<void> => {
  await securityStore.fetchBlacklist({
    page: currentPage.value,
    page_size: pageSize.value,
    search: searchQuery.value || undefined
  })
}

const debouncedSearch = debounce(() => {
  applyFilters()
}, 500)

const applyFilters = (): void => {
  securityStore.updateBlacklistPagination({
    page: 1,
    search: searchQuery.value,
    threat_level: selectedThreatLevel.value as ThreatLevel || null
  })
  loadBlacklist()
}

const applySorting = (): void => {
  // TODO: Implement sorting logic
  loadBlacklist()
}

const changePage = (page: number): void => {
  if (page < 1 || page > totalPages.value) return
  
  securityStore.updateBlacklistPagination({ page })
  loadBlacklist()
}

const showThreatInfo = (threat: ThreatEntry): void => {
  selectedThreat.value = threat
}

const confirmDelete = (entry: ThreatEntry): void => {
  if (confirm(`Are you sure you want to remove "${entry.domain}" from the blacklist?`)) {
    deleteEntry(entry.id)
  }
}

const deleteEntry = async (entryId: number): Promise<void> => {
  const success = await securityStore.deleteBlacklistEntry(entryId)
  if (success) {
    // Refresh the list
    await loadBlacklist()
  }
}

const addEntry = async (): Promise<void> => {
  if (!isValidEntry.value) return
  
  const success = await securityStore.addBlacklistEntry(newEntry.value)
  if (success) {
    showAddForm.value = false
    // Reset form
    newEntry.value = {
      domain: '',
      ip_address: '',
      threat_level: 'medium' as ThreatLevel,
      reason: '',
      ai_analysis_summary: ''
    }
    // Refresh the list
    await loadBlacklist()
  }
}

// UI Helper methods
const getThreatLevelClass = (level: string): string => {
  const classes = {
    critical: 'bg-danger',
    high: 'bg-warning',
    medium: 'bg-info',
    low: 'bg-secondary'
  }
  return classes[level as keyof typeof classes] || 'bg-secondary'
}

const getThreatLevelIcon = (level: string): string => {
  const icons = {
    critical: 'bi-exclamation-triangle-fill',
    high: 'bi-exclamation-triangle',
    medium: 'bi-exclamation-circle',
    low: 'bi-info-circle'
  }
  return icons[level as keyof typeof icons] || 'bi-info-circle'
}

const getSourceBadgeClass = (source: string): string => {
  return source === 'AI_SYSTEM' ? 'bg-primary' : 'bg-success'
}

const getSourceLabel = (source: string): string => {
  return source === 'AI_SYSTEM' ? 'AI Detection' : 'Manual'
}

const formatDate = (dateString: string): string => {
  return new Date(dateString).toLocaleDateString()
}

// Lifecycle
onMounted(() => {
  loadBlacklist()
})

// Watchers
watch(currentPage, () => {
  loadBlacklist()
})
</script>

<style scoped>
.blacklist-table {
  max-width: 1200px;
  margin: 0 auto;
}

.table-row:hover {
  background-color: #f8f9fa;
}

.domain-cell {
  min-width: 150px;
}

.action-buttons {
  display: flex;
  gap: 0.25rem;
}

.stats-cards .card {
  border: 1px solid #dee2e6;
  transition: transform 0.2s ease-in-out;
}

.stats-cards .card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.1);
}

.filters-section {
  background-color: #f8f9fa;
}

.table-container {
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.modal.show {
  display: block !important;
}
</style> 