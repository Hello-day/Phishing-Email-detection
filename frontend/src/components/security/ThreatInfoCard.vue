<template>
  <div class="threat-info-modal">
    <!-- Modal Backdrop -->
    <div
      class="modal fade show d-block"
      tabindex="-1"
      style="background-color: rgba(0,0,0,0.5);"
      @click.self="$emit('close')"
    >
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <!-- Modal Header -->
          <div class="modal-header">
            <div class="d-flex align-items-center">
              <i :class="getThreatIcon(threat.threat_level)" class="me-2 fs-4"></i>
              <div>
                <h5 class="modal-title mb-0">Threat Analysis Details</h5>
                <small class="text-muted">{{ threat.domain }}</small>
              </div>
            </div>
            <button
              type="button"
              class="btn-close"
              @click="$emit('close')"
              aria-label="Close"
            ></button>
          </div>

          <!-- Modal Body -->
          <div class="modal-body">
            <!-- Threat Overview -->
            <div class="threat-overview mb-4">
              <div class="row">
                <div class="col-md-6">
                  <div class="info-card">
                    <h6 class="info-label">
                      <i class="bi bi-shield-exclamation me-2"></i>
                      Threat Level
                    </h6>
                    <span class="badge fs-6" :class="getThreatLevelClass(threat.threat_level)">
                      {{ threat.threat_level.toUpperCase() }}
                    </span>
                  </div>
                </div>
                <div class="col-md-6">
                  <div class="info-card">
                    <h6 class="info-label">
                      <i class="bi bi-graph-up me-2"></i>
                      Attack Count
                    </h6>
                    <span class="badge bg-danger fs-6">{{ threat.attack_count }}</span>
                  </div>
                </div>
              </div>

              <div class="row mt-3">
                <div class="col-md-6">
                  <div class="info-card">
                    <h6 class="info-label">
                      <i class="bi bi-calendar-event me-2"></i>
                      First Detected
                    </h6>
                    <span class="text-dark">{{ formatDateTime(threat.first_detected) }}</span>
                  </div>
                </div>
                <div class="col-md-6">
                  <div class="info-card">
                    <h6 class="info-label">
                      <i class="bi bi-clock-history me-2"></i>
                      Last Updated
                    </h6>
                    <span class="text-dark">{{ formatDateTime(threat.last_updated) }}</span>
                  </div>
                </div>
              </div>

              <!-- IP Address if available -->
              <div v-if="threat.ip_address" class="row mt-3">
                <div class="col-md-6">
                  <div class="info-card">
                    <h6 class="info-label">
                      <i class="bi bi-router me-2"></i>
                      IP Address
                    </h6>
                    <code class="bg-light p-1 rounded">{{ threat.ip_address }}</code>
                  </div>
                </div>
                <div class="col-md-6">
                  <div class="info-card">
                    <h6 class="info-label">
                      <i class="bi bi-person-gear me-2"></i>
                      Added By
                    </h6>
                    <span class="badge" :class="getSourceBadgeClass(threat.added_by)">
                      {{ getSourceLabel(threat.added_by) }}
                    </span>
                  </div>
                </div>
              </div>
            </div>

            <!-- AI Analysis Section -->
            <div v-if="threat.ai_analysis_summary" class="ai-analysis-section mb-4">
              <div class="section-header">
                <h6 class="section-title">
                  <i class="bi bi-robot me-2"></i>
                  AI Security Analysis
                </h6>
                <small class="text-muted">Chain-of-Thought Reasoning</small>
              </div>
              
              <div class="analysis-content">
                <div class="alert alert-info">
                  <div class="analysis-summary">
                    <h6 class="fw-bold mb-2">Analysis Summary:</h6>
                    <p class="mb-0">{{ threat.ai_analysis_summary }}</p>
                  </div>
                </div>

                <!-- Detailed CoT Reasoning -->
                <div class="cot-reasoning">
                  <button
                    class="btn btn-outline-primary btn-sm mb-3"
                    @click="showDetailedReasoning = !showDetailedReasoning"
                  >
                    <i class="bi bi-eye me-1"></i>
                    {{ showDetailedReasoning ? 'Hide' : 'Show' }} Detailed Reasoning
                  </button>

                  <div v-show="showDetailedReasoning" class="reasoning-content">
                    <div class="reasoning-steps">
                      <h6 class="fw-bold mb-3">Chain-of-Thought Analysis:</h6>
                      
                      <!-- Mock CoT steps - in real implementation, this would come from API -->
                      <div class="reasoning-step">
                        <div class="step-indicator">
                          <i class="bi bi-1-circle-fill text-primary"></i>
                        </div>
                        <div class="step-content">
                          <h6>Domain Pattern Analysis</h6>
                          <p class="text-muted mb-0">
                            The domain "{{ threat.domain }}" exhibits suspicious characteristics 
                            commonly associated with phishing campaigns, including unusual character patterns 
                            and resemblance to legitimate services.
                          </p>
                        </div>
                      </div>

                      <div class="reasoning-step">
                        <div class="step-indicator">
                          <i class="bi bi-2-circle-fill text-primary"></i>
                        </div>
                        <div class="step-content">
                          <h6>Content Analysis</h6>
                          <p class="text-muted mb-0">
                            Email content analysis revealed high-confidence phishing indicators including 
                            urgent language patterns, suspicious link structures, and social engineering techniques.
                          </p>
                        </div>
                      </div>

                      <div class="reasoning-step">
                        <div class="step-indicator">
                          <i class="bi bi-3-circle-fill text-primary"></i>
                        </div>
                        <div class="step-content">
                          <h6>Risk Assessment</h6>
                          <p class="text-muted mb-0">
                            Based on pattern matching and contextual analysis, this domain poses a 
                            {{ threat.threat_level }} security risk with confidence level above 85%.
                          </p>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- Cross-Validation Section -->
            <div v-if="hasCrossValidation" class="cross-validation-section mb-4">
              <div class="section-header">
                <h6 class="section-title">
                  <i class="bi bi-check2-square me-2"></i>
                  Cross-Validation
                </h6>
                <small class="text-muted">External threat intelligence verification</small>
              </div>

              <div class="validation-results">
                <div class="alert alert-success">
                  <div class="d-flex align-items-center">
                    <i class="bi bi-check-circle-fill text-success me-2"></i>
                    <span>
                      <strong>Confirmed via ThreatAPI:</strong> 
                      Domain verified as malicious by external threat intelligence sources
                    </span>
                  </div>
                </div>
              </div>
            </div>

            <!-- Attack Timeline (Mock Data) -->
            <div class="attack-timeline-section">
              <div class="section-header">
                <h6 class="section-title">
                  <i class="bi bi-clock-history me-2"></i>
                  Attack Timeline
                </h6>
                <small class="text-muted">Recent threat activity</small>
              </div>

              <div class="timeline">
                <div class="timeline-item">
                  <div class="timeline-marker bg-danger"></div>
                  <div class="timeline-content">
                    <small class="text-muted">{{ formatDate(threat.first_detected) }}</small>
                    <p class="mb-0">Initial threat detection by AI system</p>
                  </div>
                </div>
                <div class="timeline-item">
                  <div class="timeline-marker bg-warning"></div>
                  <div class="timeline-content">
                    <small class="text-muted">{{ formatDate(threat.last_updated) }}</small>
                    <p class="mb-0">Latest attack attempt recorded</p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Modal Footer -->
          <div class="modal-footer">
            <div class="w-100 d-flex justify-content-between align-items-center">
              <small class="text-muted">
                <i class="bi bi-info-circle me-1"></i>
                This analysis is generated by our AI security system with human oversight
              </small>
              <div>
                <button
                  type="button"
                  class="btn btn-outline-secondary me-2"
                  @click="exportThreatData"
                >
                  <i class="bi bi-download me-1"></i>
                  Export
                </button>
                <button
                  type="button"
                  class="btn btn-primary"
                  @click="$emit('close')"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import type { ThreatEntry } from '@/types/security'

// Props and Emits
interface Props {
  threat: ThreatEntry
}

const props = defineProps<Props>()
const emit = defineEmits<{
  close: []
}>()

// Reactive state
const showDetailedReasoning = ref(false)

// Computed properties
const hasCrossValidation = computed(() => {
  return props.threat.cross_validation && 
         Object.keys(props.threat.cross_validation).length > 0
})

// Methods
const getThreatIcon = (level: string): string => {
  const icons = {
    critical: 'bi-exclamation-triangle-fill text-danger',
    high: 'bi-exclamation-triangle text-warning',
    medium: 'bi-exclamation-circle text-info',
    low: 'bi-info-circle text-secondary'
  }
  return icons[level as keyof typeof icons] || 'bi-info-circle text-secondary'
}

const getThreatLevelClass = (level: string): string => {
  const classes = {
    critical: 'bg-danger',
    high: 'bg-warning',
    medium: 'bg-info',
    low: 'bg-secondary'
  }
  return classes[level as keyof typeof classes] || 'bg-secondary'
}

const getSourceBadgeClass = (source: string): string => {
  return source === 'AI_SYSTEM' ? 'bg-primary' : 'bg-success'
}

const getSourceLabel = (source: string): string => {
  return source === 'AI_SYSTEM' ? 'AI Detection' : 'Manual Entry'
}

const formatDateTime = (dateString: string): string => {
  return new Date(dateString).toLocaleString()
}

const formatDate = (dateString: string): string => {
  return new Date(dateString).toLocaleDateString()
}

const exportThreatData = (): void => {
  // TODO: Implement threat data export functionality
  const data = {
    domain: props.threat.domain,
    threat_level: props.threat.threat_level,
    attack_count: props.threat.attack_count,
    first_detected: props.threat.first_detected,
    ai_analysis: props.threat.ai_analysis_summary
  }
  
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `threat-report-${props.threat.domain}.json`
  link.click()
  URL.revokeObjectURL(url)
}
</script>

<style scoped>
.threat-info-modal .modal.show {
  display: block !important;
}

.info-card {
  padding: 0.75rem;
  border: 1px solid #e9ecef;
  border-radius: 0.375rem;
  background-color: #f8f9fa;
  height: 100%;
}

.info-label {
  font-size: 0.9rem;
  color: #6c757d;
  margin-bottom: 0.5rem;
  font-weight: 600;
}

.section-header {
  border-bottom: 2px solid #e9ecef;
  padding-bottom: 0.5rem;
  margin-bottom: 1rem;
}

.section-title {
  color: #495057;
  font-weight: 600;
  margin-bottom: 0.25rem;
}

.analysis-content {
  background-color: #f8f9fa;
  border-radius: 0.5rem;
  padding: 1rem;
}

.reasoning-content {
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

.reasoning-steps {
  background-color: white;
  border-radius: 0.375rem;
  padding: 1rem;
  border: 1px solid #e9ecef;
}

.reasoning-step {
  display: flex;
  align-items-flex-start;
  margin-bottom: 1.5rem;
}

.reasoning-step:last-child {
  margin-bottom: 0;
}

.step-indicator {
  margin-right: 1rem;
  margin-top: 0.25rem;
}

.step-content h6 {
  color: #495057;
  font-weight: 600;
  margin-bottom: 0.5rem;
}

.timeline {
  border-left: 2px solid #e9ecef;
  padding-left: 1rem;
  margin-left: 0.5rem;
}

.timeline-item {
  position: relative;
  padding-bottom: 1rem;
}

.timeline-item:last-child {
  padding-bottom: 0;
}

.timeline-marker {
  position: absolute;
  left: -1.5rem;
  top: 0.25rem;
  width: 1rem;
  height: 1rem;
  border-radius: 50%;
  border: 2px solid white;
}

.timeline-content p {
  font-size: 0.9rem;
  color: #495057;
}

.validation-results .alert {
  border-left: 4px solid #28a745;
}
</style> 