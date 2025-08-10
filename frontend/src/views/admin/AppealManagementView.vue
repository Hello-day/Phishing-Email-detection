<template>
  <div class="appeal-management-view">
    <div class="container mx-auto px-4 py-8">
      <!-- Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
          Appeal Management
        </h1>
        <p class="text-gray-600 dark:text-gray-400 mt-2">
          Review and process user-submitted email analysis appeals
        </p>
      </div>

      <!-- Statistics Cards -->
      <div class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6">
          <div class="flex items-center">
            <div class="p-3 rounded-full bg-yellow-100 dark:bg-yellow-900">
              <svg class="w-6 h-6 text-yellow-600 dark:text-yellow-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
            </div>
            <div class="ml-4">
              <p class="text-sm font-medium text-gray-500 dark:text-gray-400">Pending</p>
              <p class="text-2xl font-semibold text-gray-900 dark:text-white">{{ stats.pending }}</p>
            </div>
          </div>
        </div>

        <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6">
          <div class="flex items-center">
            <div class="p-3 rounded-full bg-blue-100 dark:bg-blue-900">
              <svg class="w-6 h-6 text-blue-600 dark:text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path>
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"></path>
              </svg>
            </div>
            <div class="ml-4">
              <p class="text-sm font-medium text-gray-500 dark:text-gray-400">In Review</p>
              <p class="text-2xl font-semibold text-gray-900 dark:text-white">{{ stats.inReview }}</p>
            </div>
          </div>
        </div>

        <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6">
          <div class="flex items-center">
            <div class="p-3 rounded-full bg-green-100 dark:bg-green-900">
              <svg class="w-6 h-6 text-green-600 dark:text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
            </div>
            <div class="ml-4">
              <p class="text-sm font-medium text-gray-500 dark:text-gray-400">Resolved</p>
              <p class="text-2xl font-semibold text-gray-900 dark:text-white">{{ stats.resolved }}</p>
            </div>
          </div>
        </div>

        <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6">
          <div class="flex items-center">
            <div class="p-3 rounded-full bg-red-100 dark:bg-red-900">
              <svg class="w-6 h-6 text-red-600 dark:text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
              </svg>
            </div>
            <div class="ml-4">
              <p class="text-sm font-medium text-gray-500 dark:text-gray-400">Rejected</p>
              <p class="text-2xl font-semibold text-gray-900 dark:text-white">{{ stats.rejected }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Filters -->
      <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 mb-6">
        <div class="flex flex-col md:flex-row md:items-center md:justify-between space-y-4 md:space-y-0">
          <div class="flex flex-col md:flex-row space-y-4 md:space-y-0 md:space-x-4">
            <!-- Search -->
            <div class="relative">
              <input
                v-model="searchQuery"
                type="text"
                placeholder="Search appeals or users..."
                class="pl-10 pr-4 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:text-white"
              />
              <svg class="absolute left-3 top-2.5 h-5 w-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
              </svg>
            </div>

            <!-- Type Filter -->
            <select
              v-model="selectedType"
              class="px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:text-white"
            >
              <option value="">All Types</option>
              <option value="false_positive">False Positive</option>
              <option value="false_negative">False Negative</option>
              <option value="analysis_error">Analysis Error</option>
              <option value="other">Other</option>
            </select>

            <!-- Status Filter -->
            <select
              v-model="selectedStatus"
              class="px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:text-white"
            >
              <option value="">All Status</option>
              <option value="pending">Pending</option>
              <option value="in_review">In Review</option>
              <option value="resolved">Resolved</option>
              <option value="rejected">Rejected</option>
            </select>

            <!-- Priority Filter -->
            <select
              v-model="selectedPriority"
              class="px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:text-white"
            >
              <option value="">All Priorities</option>
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="urgent">Urgent</option>
            </select>
          </div>

          <div class="flex space-x-4">
            <button
              @click="exportAppeals"
              class="px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 transition-colors"
            >
              Export Report
            </button>
          </div>
        </div>
      </div>

      <!-- Appeals List -->
      <div class="space-y-6">
        <div
          v-for="appeal in filteredAppeals"
          :key="appeal.id"
          class="bg-white dark:bg-gray-800 rounded-lg shadow-md overflow-hidden"
        >
          <div class="p-6">
            <!-- Appeal Header -->
            <div class="flex justify-between items-start mb-4">
              <div class="flex items-center space-x-4">
                <div class="flex-shrink-0">
                  <div class="h-10 w-10 rounded-full bg-gray-300 dark:bg-gray-600 flex items-center justify-center">
                    <span class="text-sm font-medium text-gray-700 dark:text-gray-300">
                      {{ appeal.user_name.charAt(0) }}
                    </span>
                  </div>
                </div>
                <div>
                  <h3 class="text-lg font-medium text-gray-900 dark:text-white">
                    {{ getAppealTypeText(appeal.type) }}
                  </h3>
                  <p class="text-sm text-gray-500 dark:text-gray-400">
                    Appeal ID: {{ appeal.id }} | User: {{ appeal.user_name }} | Submitted: {{ formatDate(appeal.created_at) }}
                  </p>
                </div>
              </div>
              <div class="flex items-center space-x-2">
                <span
                  :class="[
                    'px-2 py-1 text-xs font-medium rounded-full',
                    getPriorityClass(appeal.priority)
                  ]"
                >
                  {{ getPriorityText(appeal.priority) }}
                </span>
                <span
                  :class="[
                    'px-2 py-1 text-xs font-medium rounded-full',
                    getStatusClass(appeal.status)
                  ]"
                >
                  {{ getStatusText(appeal.status) }}
                </span>
              </div>
            </div>

            <!-- Appeal Content -->
            <div class="mb-4">
              <h4 class="text-sm font-medium text-gray-900 dark:text-white mb-2">Appeal Content:</h4>
              <p class="text-sm text-gray-700 dark:text-gray-300 bg-gray-50 dark:bg-gray-700 p-3 rounded-md">
                {{ appeal.description }}
              </p>
            </div>

            <!-- Email Content (if provided) -->
            <div v-if="appeal.email_content" class="mb-4">
              <h4 class="text-sm font-medium text-gray-900 dark:text-white mb-2">Related Email Content:</h4>
              <div class="text-sm text-gray-700 dark:text-gray-300 bg-gray-50 dark:bg-gray-700 p-3 rounded-md max-h-32 overflow-y-auto">
                {{ appeal.email_content }}
              </div>
            </div>

            <!-- Admin Response -->
            <div v-if="appeal.admin_response" class="mb-4">
              <h4 class="text-sm font-medium text-gray-900 dark:text-white mb-2">Admin Response:</h4>
              <div class="bg-blue-50 dark:bg-blue-900/20 p-3 rounded-md">
                <p class="text-sm text-blue-800 dark:text-blue-200">{{ appeal.admin_response }}</p>
                <p class="text-xs text-blue-600 dark:text-blue-400 mt-2">
                  Response Time: {{ formatDate(appeal.resolved_at) }} | Processed by: {{ appeal.admin_name }}
                </p>
              </div>
            </div>

            <!-- Action Buttons -->
            <div v-if="appeal.status === 'pending' || appeal.status === 'in_review'" class="flex justify-end space-x-4">
              <button
                @click="reviewAppeal(appeal)"
                class="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors"
              >
                Start Review
              </button>
              <button
                @click="resolveAppeal(appeal)"
                class="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 transition-colors"
              >
                Resolve Appeal
              </button>
              <button
                @click="rejectAppeal(appeal)"
                class="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 transition-colors"
              >
                Reject Appeal
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-if="filteredAppeals.length === 0" class="text-center py-12">
        <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
        </svg>
        <h3 class="mt-2 text-sm font-medium text-gray-900 dark:text-white">No Appeals</h3>
        <p class="mt-1 text-sm text-gray-500 dark:text-gray-400">There are currently no appeals matching the criteria.</p>
      </div>

      <!-- Success/Error Messages -->
      <div v-if="message" class="mt-4">
        <div
          :class="[
            'p-4 rounded-md',
            messageType === 'success' ? 'bg-green-100 text-green-800 dark:bg-green-800 dark:text-green-100' : 'bg-red-100 text-red-800 dark:bg-red-800 dark:text-red-100'
          ]"
        >
          {{ message }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/authStore'

const authStore = useAuthStore()

// UI state
const searchQuery = ref('')
const selectedType = ref('')
const selectedStatus = ref('')
const selectedPriority = ref('')
const message = ref('')
const messageType = ref<'success' | 'error'>('success')

// Statistics
const stats = reactive({
  pending: 12,
  inReview: 5,
  resolved: 89,
  rejected: 23
})

// Mock appeals data
const appeals = ref([
  {
    id: 1,
    user_name: 'John Doe',
    user_email: 'john@example.com',
    type: 'false_positive',
    priority: 'high',
    status: 'pending',
    description: 'This is a normal notification email from my bank, but was incorrectly flagged as phishing by the system. The email content is about account balance changes, sent from the official customer service email.',
    email_content: 'From: service@bank.com\nSubject: Account Balance Change Notification\n\nDear Customer, a transaction has occurred on your account...',
    admin_response: null,
    admin_name: null,
    created_at: '2024-01-20T10:30:00Z',
    resolved_at: null
  },
  {
    id: 2,
    user_name: 'Alice Smith',
    user_email: 'alice@example.com',
    type: 'analysis_error',
    priority: 'medium',
    status: 'in_review',
    description: 'The analysis result shows a threat type that does not match the actual situation. The email was marked as malware, but it is actually a normal work email.',
    email_content: 'From: colleague@company.com\nSubject: Project Documentation\n\nPlease review the project documentation in the attachment...',
    admin_response: null,
    admin_name: null,
    created_at: '2024-01-19T15:45:00Z',
    resolved_at: null
  },
  {
    id: 3,
    user_name: 'Bob Johnson',
    user_email: 'bob@example.com',
    type: 'false_negative',
    priority: 'urgent',
    status: 'resolved',
    description: 'Received an obvious phishing email, but the system did not detect it. The email requests clicking a link to update bank information.',
    email_content: 'From: fake-bank@evil.com\nSubject: Urgent: Please Update Your Bank Information\n\nClick this link to update immediately...',
    admin_response: 'After review, this is confirmed to be a false negative case. We have updated the detection model and added this email to the training data. Thank you for your feedback!',
    admin_name: 'Admin User',
    created_at: '2024-01-18T09:20:00Z',
    resolved_at: '2024-01-19T14:30:00Z'
  }
])

// Computed properties
const filteredAppeals = computed(() => {
  let filtered = appeals.value

  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(appeal =>
      appeal.description.toLowerCase().includes(query) ||
      appeal.user_name.toLowerCase().includes(query) ||
      appeal.user_email.toLowerCase().includes(query)
    )
  }

  if (selectedType.value) {
    filtered = filtered.filter(appeal => appeal.type === selectedType.value)
  }

  if (selectedStatus.value) {
    filtered = filtered.filter(appeal => appeal.status === selectedStatus.value)
  }

  if (selectedPriority.value) {
    filtered = filtered.filter(appeal => appeal.priority === selectedPriority.value)
  }

  return filtered
})

// Methods
const getAppealTypeText = (type: string) => {
  const types: Record<string, string> = {
    'false_positive': 'False Positive Appeal',
    'false_negative': 'False Negative Appeal',
    'analysis_error': 'Analysis Error',
    'other': 'Other Issues'
  }
  return types[type] || type
}

const getStatusText = (status: string) => {
  const statuses: Record<string, string> = {
    'pending': 'Pending',
    'in_review': 'In Review',
    'resolved': 'Resolved',
    'rejected': 'Rejected'
  }
  return statuses[status] || status
}

const getStatusClass = (status: string) => {
  const classes: Record<string, string> = {
    'pending': 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-300',
    'in_review': 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-300',
    'resolved': 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-300',
    'rejected': 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-300'
  }
  return classes[status] || 'bg-gray-100 text-gray-800'
}

const getPriorityText = (priority: string) => {
  const priorities: Record<string, string> = {
    'low': 'Low',
    'medium': 'Medium',
    'high': 'High',
    'urgent': 'Urgent'
  }
  return priorities[priority] || priority
}

const getPriorityClass = (priority: string) => {
  const classes: Record<string, string> = {
    'low': 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-300',
    'medium': 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-300',
    'high': 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-300',
    'urgent': 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-300'
  }
  return classes[priority] || 'bg-gray-100 text-gray-800'
}

const formatDate = (dateString?: string) => {
  if (!dateString) return 'Unknown'
  return new Date(dateString).toLocaleString('zh-CN')
}

const reviewAppeal = async (appeal: any) => {
  try {
    appeal.status = 'in_review'
    message.value = `Appeal #${appeal.id} review started`
    messageType.value = 'success'
  } catch (error) {
    message.value = 'Operation failed'
    messageType.value = 'error'
  }
}

const resolveAppeal = async (appeal: any) => {
  const response = prompt('Please enter resolution and response content:')
  if (!response) return

  try {
    appeal.status = 'resolved'
    appeal.admin_response = response
    appeal.admin_name = authStore.user?.first_name + ' ' + authStore.user?.last_name
    appeal.resolved_at = new Date().toISOString()
    
    message.value = `Appeal #${appeal.id} Resolved`
    messageType.value = 'success'
  } catch (error) {
    message.value = 'Operation Failed'
    messageType.value = 'error'
  }
}

const rejectAppeal = async (appeal: any) => {
  const reason = prompt('Please enter rejection reason:')
  if (!reason) return

  try {
    appeal.status = 'rejected'
    appeal.admin_response = reason
    appeal.admin_name = authStore.user?.first_name + ' ' + authStore.user?.last_name
    appeal.resolved_at = new Date().toISOString()
    
    message.value = `Appeal #${appeal.id} Rejected`
    messageType.value = 'success'
  } catch (error) {
    message.value = 'Operation Failed'
    messageType.value = 'error'
  }
}

const exportAppeals = () => {
  message.value = 'Appeal report export feature in development...'
  messageType.value = 'success'
}

onMounted(() => {
  // Load appeals data
  // This would be replaced with actual API call
})
</script>

<style scoped>
.appeal-management-view {
  min-height: calc(100vh - 64px);
  background-color: #f9fafb;
}

.dark .appeal-management-view {
  background-color: #111827;
}
</style>
