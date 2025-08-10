<template>
  <div class="whitelist-table">
    <!-- Header Section -->
    <div class="table-header mb-4">
      <div class="row align-items-center">
        <div class="col-md-8">
          <h3 class="h4 mb-0">
            <i class="bi bi-shield-check me-2 text-success"></i>
            Security Whitelist
          </h3>
          <p class="text-muted mb-0">
            Trusted domains and IPs that bypass AI detection
          </p>
          <div class="alert alert-warning mt-2 mb-0">
            <i class="bi bi-exclamation-triangle me-2"></i>
            <strong>Important:</strong> Whitelisted domains bypass AI detection. Only add completely trusted sources.
          </div>
        </div>
        <div class="col-md-4 text-md-end">
          <button
            v-if="isAdmin"
            class="btn btn-outline-success"
            @click="showAddForm = true"
          >
            <i class="bi bi-plus-circle me-1"></i>
            Add Trusted Domain
          </button>
        </div>
      </div>
    </div>

    <!-- Search and Filters -->
    <div class="filters-section card mb-4">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-6">
            <label class="form-label">Search Trusted Domains</label>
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
            <label class="form-label">Filter by Source</label>
            <select v-model="sourceFilter" class="form-select" @change="applyFilters">
              <option value="">All Sources</option>
              <option value="admin">Admin Added</option>
              <option value="appeal">User Appeals</option>
              <option value="system">System Generated</option>
            </select>
          </div>
          <div class="col-md-3">
            <label class="form-label">Sort By</label>
            <select v-model="sortBy" class="form-select" @change="applySorting">
              <option value="added_date">Date Added</option>
              <option value="domain">Domain Name</option>
              <option value="added_by">Added By</option>
            </select>
          </div>
        </div>
      </div>
    </div>

    <!-- Statistics -->
    <div class="stats-section row mb-4">
      <div class="col-lg-4 col-md-6 mb-3">
        <div class="card text-center">
          <div class="card-body">
            <h5 class="card-title text-success">{{ totalWhitelisted }}</h5>
            <p class="card-text text-muted">Trusted Domains</p>
          </div>
        </div>
      </div>
      <div class="col-lg-4 col-md-6 mb-3">
        <div class="card text-center">
          <div class="card-body">
            <h5 class="card-title text-info">{{ adminAdded }}</h5>
            <p class="card-text text-muted">Admin Approved</p>
          </div>
        </div>
      </div>
      <div class="col-lg-4 col-md-6 mb-3">
        <div class="card text-center">
          <div class="card-body">
            <h5 class="card-title text-primary">{{ appealApproved }}</h5>
            <p class="card-text text-muted">User Appeals</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Whitelist Table -->
    <div class="table-container card">
      <div class="card-header d-flex justify-content-between align-items-center">
        <h5 class="card-title mb-0">
          Trusted Entries ({{ whitelistEntries.length }})
        </h5>
        <div class="info-tooltip">
          <i 
            class="bi bi-info-circle text-muted"
            data-bs-toggle="tooltip"
            title="These domains and IPs are trusted and will bypass all AI security checks"
          ></i>
        </div>
      </div>
      <div class="card-body p-0">
        <div v-if="isLoading" class="text-center p-4">
          <div class="spinner-border text-success" role="status">
            <span class="visually-hidden">Loading...</span>
          </div>
          <p class="mt-2 text-muted">Loading whitelist entries...</p>
        </div>

        <div v-else-if="whitelistEntries.length === 0" class="text-center p-4">
          <i class="bi bi-shield-slash text-muted" style="font-size: 3rem;"></i>
          <h5 class="mt-3">No Trusted Domains</h5>
          <p class="text-muted">No whitelist entries found. Add trusted domains to bypass security checks.</p>
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover mb-0">
            <thead class="table-success">
              <tr>
                <th scope="col">Domain/IP</th>
                <th scope="col">Added By</th>
                <th scope="col">Date Added</th>
                <th scope="col">Reason</th>
                <th scope="col">Status</th>
                <th scope="col">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="entry in whitelistEntries"
                :key="entry.id"
                class="table-row"
              >
                <td>
                  <div class="domain-cell">
                    <strong class="text-success">{{ entry.domain }}</strong>
                    <small v-if="entry.ip_address" class="text-muted d-block">
                      {{ entry.ip_address }}
                    </small>
                  </div>
                </td>
                <td>
                  <span class="badge" :class="getSourceBadgeClass(entry.added_by)">
                    {{ getSourceLabel(entry.added_by) }}
                  </span>
                </td>
                <td>
                  <small class="text-muted">
                    {{ formatDate(entry.added_date) }}
                  </small>
                </td>
                <td>
                  <span
                    class="reason-text"
                    :title="entry.reason"
                    @click="showFullReason(entry)"
                  >
                    {{ truncateReason(entry.reason) }}
                  </span>
                </td>
                <td>
                  <span class="badge" :class="getStatusBadgeClass(entry)">
                    <i :class="getStatusIcon(entry)" class="me-1"></i>
                    {{ getStatusLabel(entry) }}
                  </span>
                </td>
                <td>
                  <div class="action-buttons">
                    <button
                      class="btn btn-sm btn-outline-info me-1"
                      @click="showDetails(entry)"
                      title="View Details"
                    >
                      <i class="bi bi-info-circle"></i>
                    </button>
                    <button
                      v-if="isAdmin"
                      class="btn btn-sm btn-outline-danger"
                      @click="confirmRemove(entry)"
                      title="Remove from Whitelist"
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
            <h5 class="modal-title">Add Trusted Domain</h5>
            <button
              type="button"
              class="btn-close"
              @click="showAddForm = false"
            ></button>
          </div>
          <div class="modal-body">
            <div class="alert alert-warning">
              <i class="bi bi-exclamation-triangle me-2"></i>
              <strong>Warning:</strong> Adding domains to the whitelist will bypass all AI security checks. 
              Only add domains you completely trust.
            </div>
            
            <form @submit.prevent="addEntry">
              <div class="mb-3">
                <label class="form-label">Domain <span class="text-danger">*</span></label>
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
                <label class="form-label">Reason for Whitelisting <span class="text-danger">*</span></label>
                <textarea
                  v-model="newEntry.reason"
                  class="form-control"
                  rows="3"
                  placeholder="Explain why this domain should be trusted..."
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
              class="btn btn-success"
              @click="addEntry"
              :disabled="!isValidEntry"
            >
              Add to Whitelist
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Details Modal -->
    <div
      v-if="selectedEntry"
      class="modal fade show d-block"
      tabindex="-1"
      style="background-color: rgba(0,0,0,0.5);"
    >
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Whitelist Entry Details</h5>
            <button
              type="button"
              class="btn-close"
              @click="selectedEntry = null"
            ></button>
          </div>
          <div class="modal-body">
            <div class="row">
              <div class="col-12 mb-3">
                <strong>Domain:</strong> {{ selectedEntry.domain }}
              </div>
              <div class="col-12 mb-3" v-if="selectedEntry.ip_address">
                <strong>IP Address:</strong> {{ selectedEntry.ip_address }}
              </div>
              <div class="col-6 mb-3">
                <strong>Added By:</strong> {{ selectedEntry.added_by }}
              </div>
              <div class="col-6 mb-3">
                <strong>Date Added:</strong> {{ formatDate(selectedEntry.added_date) }}
              </div>
              <div class="col-12 mb-3" v-if="selectedEntry.approved_by">
                <strong>Approved By:</strong> {{ selectedEntry.approved_by }}
                <small class="text-muted d-block">
                  on {{ formatDate(selectedEntry.approval_date!) }}
                </small>
              </div>
              <div class="col-12">
                <strong>Reason:</strong>
                <p class="mt-2">{{ selectedEntry.reason }}</p>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button
              type="button"
              class="btn btn-primary"
              @click="selectedEntry = null"
            >
              Close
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
import { ref, computed, onMounted } from 'vue'
import { useSecurityStore } from '@/stores/securityStore'
import { useAuthStore } from '@/stores/authStore'
import type { WhitelistEntry } from '@/types/security'
import { debounce } from 'lodash-es'

// Stores
const securityStore = useSecurityStore()
const authStore = useAuthStore()

// Reactive state
const searchQuery = ref('')
const sourceFilter = ref('')
const sortBy = ref('added_date')
const showAddForm = ref(false)
const selectedEntry = ref<WhitelistEntry | null>(null)
const newEntry = ref({
  domain: '',
  ip_address: '',
  reason: ''
})

// Computed properties
const isAdmin = computed(() => authStore.isAdmin)
const isLoading = computed(() => securityStore.isLoading)
const error = computed(() => securityStore.error)
const whitelistEntries = computed(() => securityStore.whitelist)
const currentPage = computed(() => securityStore.whitelistPagination.page)
const pageSize = computed(() => securityStore.whitelistPagination.page_size)
const totalCount = computed(() => securityStore.whitelistPagination.total_count)
const totalPages = computed(() => Math.ceil(totalCount.value / pageSize.value))

const totalWhitelisted = computed(() => whitelistEntries.value.length)
const adminAdded = computed(() => 
  whitelistEntries.value.filter(entry => entry.added_by.includes('admin')).length
)
const appealApproved = computed(() => 
  whitelistEntries.value.filter(entry => entry.reason.toLowerCase().includes('appeal')).length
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
  return newEntry.value.domain.trim() && newEntry.value.reason.trim()
})

// Methods
const loadWhitelist = async (): Promise<void> => {
  await securityStore.fetchWhitelist({
    page: currentPage.value,
    page_size: pageSize.value,
    search: searchQuery.value || undefined
  })
}

const debouncedSearch = debounce(() => {
  applyFilters()
}, 500)

const applyFilters = (): void => {
  securityStore.updateWhitelistPagination({
    page: 1,
    search: searchQuery.value
  })
  loadWhitelist()
}

const applySorting = (): void => {
  // TODO: Implement sorting logic
  loadWhitelist()
}

const changePage = (page: number): void => {
  if (page < 1 || page > totalPages.value) return
  
  securityStore.updateWhitelistPagination({ page })
  loadWhitelist()
}

const showDetails = (entry: WhitelistEntry): void => {
  selectedEntry.value = entry
}

const showFullReason = (entry: WhitelistEntry): void => {
  selectedEntry.value = entry
}

const confirmRemove = (entry: WhitelistEntry): void => {
  if (confirm(`Are you sure you want to remove "${entry.domain}" from the whitelist?`)) {
    removeEntry(entry.id)
  }
}

const removeEntry = async (entryId: number): Promise<void> => {
  // TODO: Implement whitelist removal
  console.log('Removing whitelist entry:', entryId)
}

const addEntry = async (): Promise<void> => {
  if (!isValidEntry.value) return
  
  // TODO: Implement whitelist addition
  console.log('Adding whitelist entry:', newEntry.value)
  
  showAddForm.value = false
  // Reset form
  newEntry.value = {
    domain: '',
    ip_address: '',
    reason: ''
  }
  // Refresh the list
  await loadWhitelist()
}

// UI Helper methods
const getSourceBadgeClass = (addedBy: string): string => {
  if (addedBy.toLowerCase().includes('admin')) return 'bg-success'
  if (addedBy.toLowerCase().includes('appeal')) return 'bg-primary'
  return 'bg-info'
}

const getSourceLabel = (addedBy: string): string => {
  if (addedBy.toLowerCase().includes('admin')) return 'Admin'
  if (addedBy.toLowerCase().includes('appeal')) return 'User Appeal'
  return 'System'
}

const getStatusBadgeClass = (entry: WhitelistEntry): string => {
  return entry.approved_by ? 'bg-success' : 'bg-warning'
}

const getStatusIcon = (entry: WhitelistEntry): string => {
  return entry.approved_by ? 'bi-check-circle' : 'bi-clock'
}

const getStatusLabel = (entry: WhitelistEntry): string => {
  return entry.approved_by ? 'Approved' : 'Pending'
}

const formatDate = (dateString: string): string => {
  return new Date(dateString).toLocaleDateString()
}

const truncateReason = (reason: string, maxLength = 50): string => {
  return reason.length > maxLength ? reason.substring(0, maxLength) + '...' : reason
}

// Lifecycle
onMounted(() => {
  loadWhitelist()
})
</script>

<style scoped>
.whitelist-table {
  max-width: 1200px;
  margin: 0 auto;
}

.table-row:hover {
  background-color: #f8f9fa;
}

.domain-cell {
  min-width: 150px;
}

.reason-text {
  cursor: pointer;
  text-decoration: underline;
  color: #6c757d;
}

.reason-text:hover {
  color: #495057;
}

.action-buttons {
  display: flex;
  gap: 0.25rem;
}

.stats-section .card {
  border: 1px solid #dee2e6;
  transition: transform 0.2s ease-in-out;
}

.stats-section .card:hover {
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