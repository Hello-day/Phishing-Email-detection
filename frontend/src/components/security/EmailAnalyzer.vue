<template>
  <div class="email-analyzer">
    <!-- Header Section -->
    <div class="analyzer-header mb-4">
      <h2 class="h4 mb-3">
        <i class="bi bi-envelope-check me-2"></i>
        Email Security Analysis
      </h2>
      <p class="text-muted">
        Analyze email content using our AI-powered phishing detection system with Chain-of-Thought explanations.
      </p>
    </div>

    <!-- Analysis Form -->
    <div class="analysis-form card">
      <div class="card-header">
        <h5 class="card-title mb-0">Email Content Input</h5>
      </div>
      <div class="card-body">
        <form @submit.prevent="analyzeEmail">
          <!-- Email Content Textarea -->
          <div class="mb-4">
            <label for="emailContent" class="form-label">
              Email Content <span class="text-danger">*</span>
            </label>
            <textarea
              id="emailContent"
              v-model="emailContent"
              class="form-control"
              rows="12"
              placeholder="Paste the email content here for analysis..."
              :disabled="isAnalyzing"
              required
            ></textarea>
            <div class="form-text">
              Character count: {{ emailContent.length }} / 50,000
            </div>
          </div>

          <!-- Analysis Options -->
          <div class="row mb-4">
            <div class="col-md-6">
              <div class="form-check form-switch">
                <input
                  id="includeExplanation"
                  v-model="includeExplanation"
                  class="form-check-input"
                  type="checkbox"
                  :disabled="isAnalyzing"
                >
                <label class="form-check-label" for="includeExplanation">
                  Generate AI Explanation
                </label>
              </div>
            </div>
            <div class="col-md-6" v-if="includeExplanation">
              <select
                v-model="explanationType"
                class="form-select"
                :disabled="isAnalyzing"
              >
                <option value="detailed">Detailed Analysis</option>
                <option value="concise">Concise Summary</option>
                <option value="structured">Structured Report</option>
              </select>
            </div>
          </div>

          <!-- Submit Button -->
          <div class="d-grid">
            <button
              type="submit"
              class="btn btn-primary btn-lg"
              :disabled="!emailContent.trim() || isAnalyzing"
            >
              <span v-if="isAnalyzing" class="spinner-border spinner-border-sm me-2"></span>
              <i v-else class="bi bi-search me-2"></i>
              {{ isAnalyzing ? 'Analyzing...' : 'Analyze Email' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Analysis Results -->
    <div v-if="analysisResult" class="analysis-results mt-4">
      <div class="card">
        <div class="card-header d-flex justify-content-between align-items-center">
          <h5 class="card-title mb-0">Analysis Results</h5>
          <small class="text-muted">
            Processed in {{ analysisResult.processing_time.toFixed(3) }}s
          </small>
        </div>
        <div class="card-body">
          <!-- Threat Level Badge -->
          <div class="threat-level mb-4">
            <div class="d-flex align-items-center mb-2">
              <span class="badge fs-6 me-3" :class="getThreatBadgeClass(analysisResult.is_phishing)">
                <i :class="getThreatIcon(analysisResult.is_phishing)" class="me-1"></i>
                {{ analysisResult.threat_level }}
              </span>
              <span class="text-muted">
                Risk Level: {{ analysisResult.risk_level }}
              </span>
            </div>
            <div class="progress mb-2" style="height: 8px;">
              <div
                class="progress-bar"
                :class="getConfidenceBarClass(analysisResult.confidence)"
                :style="{ width: (analysisResult.confidence * 100) + '%' }"
              ></div>
            </div>
            <small class="text-muted">
              Confidence: {{ (analysisResult.confidence * 100).toFixed(1) }}%
            </small>
          </div>

          <!-- Keywords and Recommendations -->
          <div class="row">
            <div class="col-md-6" v-if="analysisResult.keywords.length">
              <h6>Key Indicators</h6>
              <div class="keywords mb-3">
                <span
                  v-for="keyword in analysisResult.keywords"
                  :key="keyword"
                  class="badge bg-secondary me-1 mb-1"
                >
                  {{ keyword }}
                </span>
              </div>
            </div>
            <div class="col-md-6" v-if="analysisResult.recommendations.length">
              <h6>Recommendations</h6>
              <ul class="list-unstyled">
                <li
                  v-for="recommendation in analysisResult.recommendations"
                  :key="recommendation"
                  class="mb-1"
                >
                  <i class="bi bi-check-circle text-success me-2"></i>
                  {{ recommendation }}
                </li>
              </ul>
            </div>
          </div>

          <!-- AI Explanation -->
          <div v-if="analysisResult.explanation" class="ai-explanation mt-4">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h6 class="mb-0">
                <i class="bi bi-brain me-2"></i>
                AI Security Analysis
              </h6>
              <button
                class="btn btn-outline-secondary btn-sm"
                @click="showExplanation = !showExplanation"
              >
                {{ showExplanation ? 'Hide' : 'Show' }} Details
              </button>
            </div>
            
            <div v-show="showExplanation" class="explanation-content">
              <div class="alert alert-info">
                <div class="explanation-text" style="white-space: pre-line;">
                  {{ analysisResult.explanation }}
                </div>
              </div>
              
              <!-- Model Information -->
              <div class="model-info mt-3">
                <small class="text-muted">
                  <strong>Analysis Strategy:</strong> {{ analysisResult.strategy_used }} |
                  <strong>Quality Score:</strong> {{ analysisResult.quality_score?.toFixed(2) || 'N/A' }}
                </small>
              </div>
            </div>
          </div>

          <!-- Action Buttons -->
          <div class="action-buttons mt-4 pt-3 border-top">
            <button
              class="btn btn-outline-primary me-2"
              @click="clearResults"
            >
              <i class="bi bi-arrow-clockwise me-1"></i>
              New Analysis
            </button>
            <button
              class="btn btn-outline-secondary me-2"
              @click="saveAnalysis"
              :disabled="!analysisResult"
            >
              <i class="bi bi-bookmark me-1"></i>
              Save Results
            </button>
            <button
              v-if="analysisResult.is_phishing"
              class="btn btn-outline-warning"
              @click="submitAppeal"
            >
              <i class="bi bi-flag me-1"></i>
              Report False Positive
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
import { ref, computed } from 'vue'
import { useSecurityStore } from '@/stores/securityStore'
import type { EmailAnalysisRequest, EmailAnalysisResponse } from '@/types/security'

// Store
const securityStore = useSecurityStore()

// Reactive state
const emailContent = ref('')
const includeExplanation = ref(true)
const explanationType = ref<'detailed' | 'concise' | 'structured'>('detailed')
const showExplanation = ref(false)

// Computed properties
const isAnalyzing = computed(() => securityStore.isAnalyzing)
const analysisResult = computed(() => securityStore.currentAnalysis)
const error = computed(() => securityStore.error)

// Methods
const analyzeEmail = async (): Promise<void> => {
  if (!emailContent.value.trim()) return

  const request: EmailAnalysisRequest = {
    email_content: emailContent.value,
    include_explanation: includeExplanation.value,
    explanation_type: explanationType.value,
    store_result: true
  }

  await securityStore.analyzeEmail(request)
  
  // Auto-show explanation for phishing emails
  if (analysisResult.value?.is_phishing && analysisResult.value?.explanation) {
    showExplanation.value = true
  }
}

const clearResults = (): void => {
  securityStore.clearCurrentAnalysis()
  securityStore.clearError()
  emailContent.value = ''
  showExplanation.value = false
}

const saveAnalysis = (): void => {
  // TODO: Implement save functionality
  console.log('Saving analysis result:', analysisResult.value)
}

const submitAppeal = (): void => {
  // TODO: Navigate to appeal form or open modal
  console.log('Submitting false positive report')
}

// UI Helper methods
const getThreatBadgeClass = (isPhishing: boolean): string => {
  return isPhishing ? 'bg-danger' : 'bg-success'
}

const getThreatIcon = (isPhishing: boolean): string => {
  return isPhishing ? 'bi-shield-exclamation' : 'bi-shield-check'
}

const getConfidenceBarClass = (confidence: number): string => {
  if (confidence >= 0.8) return 'bg-success'
  if (confidence >= 0.6) return 'bg-warning'
  return 'bg-danger'
}
</script>

<style scoped>
.email-analyzer {
  max-width: 1000px;
  margin: 0 auto;
}

.analysis-form .card-header {
  background-color: #f8f9fa;
  border-bottom: 1px solid #dee2e6;
}

.threat-level .badge {
  padding: 0.5rem 1rem;
}

.keywords .badge {
  font-size: 0.8rem;
}

.explanation-content {
  animation: fadeIn 0.3s ease-in-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.explanation-text {
  font-family: 'Courier New', monospace;
  font-size: 0.9rem;
  line-height: 1.6;
}

.model-info {
  font-size: 0.8rem;
  padding: 0.5rem;
  background-color: #f8f9fa;
  border-radius: 0.25rem;
}
</style> 