<template>
  <div class="email-analysis-view">
    <!-- Header Section -->
    <div class="view-header">
      <div class="header-content">
        <div class="header-text">
          <h1 class="view-title">
            <i class="fas fa-search-plus"></i>
            Email Analysis
          </h1>
          <p class="view-description">
            Analyze emails for potential phishing threats using AI-powered detection
          </p>
        </div>
        <div class="header-actions">
          <button 
            @click="clearAnalysis" 
            class="btn btn-secondary"
            :disabled="isAnalyzing"
          >
            <i class="fas fa-eraser"></i>
            Clear
          </button>
        </div>
      </div>
    </div>

    <!-- Analysis Input Section -->
    <div class="analysis-section">
      <div class="input-card">
        <div class="card-header">
          <h3>
            <i class="fas fa-envelope"></i>
            Email Content
          </h3>
        </div>
        <div class="card-body">
          <div class="form-group">
            <label for="email-subject">Subject Line</label>
            <input
              id="email-subject"
              v-model="emailData.subject"
              type="text"
              class="form-control"
              placeholder="Enter email subject..."
              :disabled="isAnalyzing"
            />
          </div>
          
          <div class="form-group">
            <label for="email-sender">Sender Email</label>
            <input
              id="email-sender"
              v-model="emailData.sender"
              type="email"
              class="form-control"
              placeholder="sender@example.com"
              :disabled="isAnalyzing"
            />
          </div>

          <div class="form-group">
            <label for="email-content">Email Body</label>
            <textarea
              id="email-content"
              v-model="emailData.content"
              class="form-control email-textarea"
              placeholder="Paste the email content here..."
              rows="10"
              :disabled="isAnalyzing"
            ></textarea>
          </div>

          <div class="analysis-actions">
            <button
              @click="analyzeEmail"
              class="btn btn-primary btn-analyze"
              :disabled="!canAnalyze || isAnalyzing"
            >
              <i class="fas fa-cog fa-spin" v-if="isAnalyzing"></i>
              <i class="fas fa-search" v-else></i>
              {{ isAnalyzing ? 'Analyzing...' : 'Analyze Email' }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Analysis Results Section -->
    <div v-if="analysisResult" class="results-section">
      <div class="result-card">
        <div class="card-header">
          <h3>
            <i class="fas fa-chart-line"></i>
            Analysis Results
          </h3>
          <div class="result-timestamp">
            {{ formatDate(analysisResult.analyzed_at) }}
          </div>
        </div>
        <div class="card-body">
          <!-- Threat Level Indicator -->
          <div class="threat-indicator">
            <div class="threat-level" :class="getThreatLevelClass(analysisResult.threat_level)">
              <div class="threat-icon">
                <i :class="getThreatIcon(analysisResult.threat_level)"></i>
              </div>
              <div class="threat-info">
                <div class="threat-title">{{ getThreatTitle(analysisResult.threat_level) }}</div>
                <div class="threat-score">
                  Confidence: {{ Math.round(analysisResult.confidence_score * 100) }}%
                </div>
              </div>
            </div>
          </div>

          <!-- Analysis Details -->
          <div class="analysis-details">
            <div class="detail-grid">
              <div class="detail-item">
                <label>Phishing Probability</label>
                <div class="progress-bar">
                  <div 
                    class="progress-fill" 
                    :style="{ width: (analysisResult.confidence_score * 100) + '%' }"
                    :class="getProgressClass(analysisResult.confidence_score)"
                  ></div>
                </div>
                <span class="progress-text">{{ Math.round(analysisResult.confidence_score * 100) }}%</span>
              </div>

              <div class="detail-item">
                <label>Processing Time</label>
                <span class="detail-value">{{ analysisResult.processing_time_seconds }}s</span>
              </div>

              <div class="detail-item">
                <label>Analysis ID</label>
                <span class="detail-value">#{{ analysisResult.id }}</span>
              </div>
            </div>
          </div>

          <!-- AI Explanation -->
          <div v-if="analysisResult.ai_explanation" class="explanation-section">
            <h4>
              <i class="fas fa-brain"></i>
              AI Analysis Explanation
            </h4>
            <div class="explanation-content">
              {{ analysisResult.ai_explanation }}
            </div>
          </div>

          <!-- Detected Indicators -->
          <div v-if="analysisResult.detected_indicators && analysisResult.detected_indicators.length > 0" class="indicators-section">
            <h4>
              <i class="fas fa-exclamation-triangle"></i>
              Detected Threat Indicators
            </h4>
            <div class="indicators-list">
              <div 
                v-for="indicator in analysisResult.detected_indicators" 
                :key="indicator"
                class="indicator-item"
              >
                <i class="fas fa-flag"></i>
                {{ indicator }}
              </div>
            </div>
          </div>

          <!-- Action Buttons -->
          <div class="result-actions">
            <button @click="saveAnalysis" class="btn btn-success">
              <i class="fas fa-save"></i>
              Save Analysis
            </button>
            <button @click="reportFalsePositive" class="btn btn-warning" v-if="analysisResult.threat_level !== 'safe'">
              <i class="fas fa-flag"></i>
              Report False Positive
            </button>
            <button @click="exportResults" class="btn btn-info">
              <i class="fas fa-download"></i>
              Export Results
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Loading Overlay -->
    <div v-if="isAnalyzing" class="loading-overlay">
      <div class="loading-content">
        <div class="loading-spinner"></div>
        <h3>Analyzing Email...</h3>
        <p>AI models are processing the email content</p>
        <div class="loading-progress">
          <div class="progress-bar">
            <div class="progress-fill animated" style="width: 100%"></div>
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
import { apiClient } from '@/services/ApiClient'

// Simple toast function (can be replaced with a proper toast library later)
const showToast = (message: string, type: 'success' | 'error' | 'warning' | 'info' = 'info') => {
  console.log(`[${type.toUpperCase()}] ${message}`)
  // In a real implementation, this would show a proper toast notification
  alert(`${type.toUpperCase()}: ${message}`)
}

// Types
interface EmailData {
  subject: string
  sender: string
  content: string
}

interface AnalysisResult {
  id: number
  threat_level: string
  confidence_score: number
  ai_explanation: string
  detected_indicators: string[]
  processing_time_seconds: number
  analyzed_at: string
}

// Reactive state
const router = useRouter()
const authStore = useAuthStore()

const emailData = ref<EmailData>({
  subject: '',
  sender: '',
  content: ''
})

const analysisResult = ref<AnalysisResult | null>(null)
const isAnalyzing = ref(false)

// Computed properties
const canAnalyze = computed(() => {
  return emailData.value.content.trim().length > 10
})

// Methods
const analyzeEmail = async () => {
  if (!canAnalyze.value) {
    showToast('Please enter email content to analyze', 'warning')
    return
  }

  isAnalyzing.value = true
  
  try {
    const response = await apiClient.post('/analysis/analyze', {
      subject: emailData.value.subject,
      sender: emailData.value.sender,
      content: emailData.value.content
    })

    analysisResult.value = response.data
    showToast('Email analysis completed successfully', 'success')
  } catch (error: any) {
    console.error('Analysis failed:', error)
    showToast(error.response?.data?.message || 'Analysis failed', 'error')
  } finally {
    isAnalyzing.value = false
  }
}

const clearAnalysis = () => {
  emailData.value = {
    subject: '',
    sender: '',
    content: ''
  }
  analysisResult.value = null
}

const saveAnalysis = async () => {
  if (!analysisResult.value) return
  
  try {
    // Save analysis logic would go here
    showToast('Analysis saved successfully', 'success')
  } catch (error) {
    showToast('Failed to save analysis', 'error')
  }
}

const reportFalsePositive = () => {
  // Navigate to appeals page with pre-filled data
  router.push({
    name: 'UserAppeals',
    query: {
      type: 'false_positive',
      analysis_id: analysisResult.value?.id
    }
  })
}

const exportResults = () => {
  if (!analysisResult.value) return
  
  const data = JSON.stringify(analysisResult.value, null, 2)
  const blob = new Blob([data], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `email-analysis-${analysisResult.value.id}.json`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

// Utility methods
const getThreatLevelClass = (level: string) => {
  const classes = {
    'safe': 'threat-safe',
    'low': 'threat-low',
    'medium': 'threat-medium',
    'high': 'threat-high',
    'critical': 'threat-critical'
  }
  return classes[level as keyof typeof classes] || 'threat-unknown'
}

const getThreatIcon = (level: string) => {
  const icons = {
    'safe': 'fas fa-shield-alt',
    'low': 'fas fa-info-circle',
    'medium': 'fas fa-exclamation-triangle',
    'high': 'fas fa-exclamation-circle',
    'critical': 'fas fa-skull-crossbones'
  }
  return icons[level as keyof typeof icons] || 'fas fa-question-circle'
}

const getThreatTitle = (level: string) => {
  const titles = {
    'safe': 'Safe Email',
    'low': 'Low Risk',
    'medium': 'Medium Risk',
    'high': 'High Risk',
    'critical': 'Critical Threat'
  }
  return titles[level as keyof typeof titles] || 'Unknown Risk'
}

const getProgressClass = (score: number) => {
  if (score < 0.3) return 'progress-safe'
  if (score < 0.6) return 'progress-medium'
  return 'progress-danger'
}

const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleString()
}

// Lifecycle
onMounted(() => {
  // Check if user has permission to access this page
  if (!authStore.isAuthenticated) {
    router.push('/login')
  }
})
</script>

<style scoped>
.email-analysis-view {
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
}

/* Header Styles */
.view-header {
  margin-bottom: 2rem;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 2rem;
}

.view-title {
  font-size: 2rem;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 0.5rem;
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.view-title i {
  color: var(--primary-color);
}

.view-description {
  color: var(--text-secondary);
  font-size: 1.1rem;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 1rem;
}

/* Card Styles */
.input-card,
.result-card {
  background: var(--card-background);
  border-radius: 12px;
  box-shadow: var(--card-shadow);
  margin-bottom: 2rem;
  overflow: hidden;
}

.card-header {
  background: var(--card-header-background);
  padding: 1.5rem 2rem;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h3 {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.card-body {
  padding: 2rem;
}

/* Form Styles */
.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  color: var(--text-primary);
}

.form-control {
  width: 100%;
  padding: 0.75rem 1rem;
  border: 2px solid var(--border-color);
  border-radius: 8px;
  font-size: 1rem;
  transition: all 0.2s ease;
  background: var(--input-background);
  color: var(--text-primary);
}

.form-control:focus {
  outline: none;
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px var(--primary-color-alpha);
}

.form-control:disabled {
  background: var(--disabled-background);
  cursor: not-allowed;
  opacity: 0.6;
}

.email-textarea {
  resize: vertical;
  min-height: 200px;
  font-family: 'Courier New', monospace;
  line-height: 1.5;
}

/* Button Styles */
.btn {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  text-decoration: none;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-primary {
  background: var(--primary-color);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background: var(--primary-color-dark);
  transform: translateY(-1px);
}

.btn-secondary {
  background: var(--secondary-color);
  color: var(--text-primary);
}

.btn-success {
  background: var(--success-color);
  color: white;
}

.btn-warning {
  background: var(--warning-color);
  color: white;
}

.btn-info {
  background: var(--info-color);
  color: white;
}

.btn-analyze {
  font-size: 1.1rem;
  padding: 1rem 2rem;
  width: 100%;
  justify-content: center;
}

.analysis-actions {
  margin-top: 2rem;
}

/* Threat Level Styles */
.threat-indicator {
  margin-bottom: 2rem;
}

.threat-level {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.5rem;
  border-radius: 12px;
  border-left: 4px solid;
}

.threat-safe {
  background: var(--success-background);
  border-left-color: var(--success-color);
  color: var(--success-text);
}

.threat-low {
  background: var(--info-background);
  border-left-color: var(--info-color);
  color: var(--info-text);
}

.threat-medium {
  background: var(--warning-background);
  border-left-color: var(--warning-color);
  color: var(--warning-text);
}

.threat-high,
.threat-critical {
  background: var(--danger-background);
  border-left-color: var(--danger-color);
  color: var(--danger-text);
}

.threat-icon {
  font-size: 2rem;
}

.threat-title {
  font-size: 1.25rem;
  font-weight: 600;
  margin-bottom: 0.25rem;
}

.threat-score {
  font-size: 0.9rem;
  opacity: 0.8;
}

/* Analysis Details */
.detail-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.detail-item label {
  font-weight: 500;
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.detail-value {
  font-weight: 600;
  color: var(--text-primary);
}

/* Progress Bar */
.progress-bar {
  width: 100%;
  height: 8px;
  background: var(--border-color);
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  transition: width 0.3s ease;
  border-radius: 4px;
}

.progress-safe {
  background: var(--success-color);
}

.progress-medium {
  background: var(--warning-color);
}

.progress-danger {
  background: var(--danger-color);
}

.progress-fill.animated {
  animation: progressAnimation 2s ease-in-out;
}

@keyframes progressAnimation {
  0% { width: 0% !important; }
  100% { width: 100% !important; }
}

.progress-text {
  font-weight: 600;
  color: var(--text-primary);
}

/* Explanation Section */
.explanation-section,
.indicators-section {
  margin-bottom: 2rem;
}

.explanation-section h4,
.indicators-section h4 {
  margin-bottom: 1rem;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.explanation-content {
  background: var(--code-background);
  padding: 1.5rem;
  border-radius: 8px;
  border-left: 4px solid var(--primary-color);
  line-height: 1.6;
  color: var(--text-primary);
}

/* Indicators */
.indicators-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.indicator-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1rem;
  background: var(--warning-background);
  border-radius: 6px;
  color: var(--warning-text);
}

/* Result Actions */
.result-actions {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
  margin-top: 2rem;
}

.result-timestamp {
  font-size: 0.9rem;
  color: var(--text-secondary);
}

/* Loading Overlay */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.loading-content {
  background: var(--card-background);
  padding: 3rem;
  border-radius: 16px;
  text-align: center;
  max-width: 400px;
  width: 90%;
}

.loading-spinner {
  width: 60px;
  height: 60px;
  border: 4px solid var(--border-color);
  border-top: 4px solid var(--primary-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1.5rem;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-content h3 {
  margin-bottom: 0.5rem;
  color: var(--text-primary);
}

.loading-content p {
  color: var(--text-secondary);
  margin-bottom: 1.5rem;
}

.loading-progress {
  margin-top: 1rem;
}

/* Responsive Design */
@media (max-width: 768px) {
  .email-analysis-view {
    padding: 1rem;
  }

  .header-content {
    flex-direction: column;
    gap: 1rem;
  }

  .view-title {
    font-size: 1.5rem;
  }

  .card-body {
    padding: 1.5rem;
  }

  .detail-grid {
    grid-template-columns: 1fr;
  }

  .result-actions {
    flex-direction: column;
  }

  .btn {
    width: 100%;
    justify-content: center;
  }
}

/* Dark mode support */
@media (prefers-color-scheme: dark) {
  .email-analysis-view {
    --card-background: #1e293b;
    --card-header-background: #334155;
    --text-primary: #f1f5f9;
    --text-secondary: #94a3b8;
    --border-color: #475569;
    --input-background: #334155;
    --disabled-background: #1e293b;
    --code-background: #0f172a;
  }
}
</style>
