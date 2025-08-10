<template>
  <div class="appeal-form">
    <!-- Header Section -->
    <div class="form-header mb-4">
      <h3 class="h4 mb-2">
        <i class="bi bi-flag me-2"></i>
        Submit Security Appeal
      </h3>
      <p class="text-muted">
        Request review of security decisions or whitelist additions. All appeals are reviewed by our security team.
      </p>
    </div>

    <!-- Appeal Type Selection -->
    <div class="appeal-type-section card mb-4">
      <div class="card-header">
        <h5 class="card-title mb-0">Appeal Type</h5>
      </div>
      <div class="card-body">
        <div class="row">
          <div class="col-md-6 mb-3">
            <div class="appeal-option" :class="{ active: appealType === 'post_action' }">
              <input
                id="postAction"
                v-model="appealType"
                type="radio"
                value="post_action"
                class="form-check-input"
              >
              <label for="postAction" class="appeal-option-label">
                <div class="option-header">
                  <i class="bi bi-check-circle text-warning"></i>
                  <strong>Post-Action Appeal</strong>
                </div>
                <p class="option-description">
                  You have already added this domain to your local whitelist and need confirmation 
                  that it's safe. This will officially confirm the domain as a trusted entity.
                </p>
              </label>
            </div>
          </div>
          <div class="col-md-6 mb-3">
            <div class="appeal-option" :class="{ active: appealType === 'review_request' }">
              <input
                id="reviewRequest"
                v-model="appealType"
                type="radio"
                value="review_request"
                class="form-check-input"
              >
              <label for="reviewRequest" class="appeal-option-label">
                <div class="option-header">
                  <i class="bi bi-search text-info"></i>
                  <strong>Review Request</strong>
                </div>
                <p class="option-description">
                  Request a security review for a domain you believe was incorrectly flagged. 
                  Approval will add the domain to the global whitelist.
                </p>
              </label>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Appeal Form -->
    <div class="appeal-form-section card">
      <div class="card-header">
        <h5 class="card-title mb-0">Appeal Details</h5>
      </div>
      <div class="card-body">
        <form @submit.prevent="submitAppeal">
          <!-- Domain Input -->
          <div class="mb-4">
            <label for="domain" class="form-label">
              Domain or URL <span class="text-danger">*</span>
            </label>
            <input
              id="domain"
              v-model="formData.domain"
              type="text"
              class="form-control"
              :class="{ 'is-invalid': domainError }"
              placeholder="Enter the domain (e.g., example.com) or full URL"
              required
              @blur="validateDomain"
            >
            <div v-if="domainError" class="invalid-feedback">
              {{ domainError }}
            </div>
            <div class="form-text">
              Enter the domain that was incorrectly flagged or that you want to whitelist
            </div>
          </div>

          <!-- Reason Input -->
          <div class="mb-4">
            <label for="reason" class="form-label">
              Reason for Appeal <span class="text-danger">*</span>
            </label>
            <textarea
              id="reason"
              v-model="formData.reason"
              class="form-control"
              :class="{ 'is-invalid': reasonError }"
              rows="5"
              placeholder="Please provide a detailed explanation..."
              required
              @blur="validateReason"
            ></textarea>
            <div v-if="reasonError" class="invalid-feedback">
              {{ reasonError }}
            </div>
            <div class="form-text">
              <div class="character-count">
                {{ formData.reason.length }} / 1000 characters
              </div>
              <small>Provide specific details about why you believe this domain is safe or was incorrectly flagged</small>
            </div>
          </div>

          <!-- Misclassification Type (for Review Requests) -->
          <div v-if="appealType === 'review_request'" class="mb-4">
            <label class="form-label">Type of Misclassification (Optional)</label>
            <div class="row">
              <div class="col-md-6">
                <div class="form-check">
                  <input
                    id="grammarError"
                    v-model="misclassificationTypes"
                    class="form-check-input"
                    type="checkbox"
                    value="grammar_error"
                  >
                  <label class="form-check-label" for="grammarError">
                    Grammar/Language Error
                  </label>
                </div>
              </div>
              <div class="col-md-6">
                <div class="form-check">
                  <input
                    id="semanticError"
                    v-model="misclassificationTypes"
                    class="form-check-input"
                    type="checkbox"
                    value="semantic_error"
                  >
                  <label class="form-check-label" for="semanticError">
                    Semantic/Context Error
                  </label>
                </div>
              </div>
            </div>
            <div class="form-text">
              Help us improve our AI model by indicating the type of error
            </div>
          </div>

          <!-- Evidence Upload (Optional) -->
          <div class="mb-4">
            <label for="evidence" class="form-label">
              Supporting Evidence (Optional)
            </label>
            <input
              id="evidence"
              type="file"
              class="form-control"
              accept=".pdf,.doc,.docx,.txt,.png,.jpg,.jpeg"
              multiple
              @change="handleFileUpload"
            >
            <div class="form-text">
              Upload screenshots, emails, or documents that support your appeal (Max 5MB per file)
            </div>
            <div v-if="uploadedFiles.length > 0" class="uploaded-files mt-2">
              <small class="text-muted">Uploaded files:</small>
              <ul class="list-unstyled">
                <li v-for="(file, index) in uploadedFiles" :key="index" class="d-flex align-items-center mt-1">
                  <i class="bi bi-paperclip me-2"></i>
                  <span>{{ file.name }}</span>
                  <button
                    type="button"
                    class="btn btn-sm btn-outline-danger ms-2"
                    @click="removeFile(index)"
                  >
                    <i class="bi bi-x"></i>
                  </button>
                </li>
              </ul>
            </div>
          </div>

          <!-- Terms and Conditions -->
          <div class="mb-4">
            <div class="form-check">
              <input
                id="agreeTerms"
                v-model="agreeToTerms"
                class="form-check-input"
                type="checkbox"
                required
              >
              <label class="form-check-label" for="agreeTerms">
                I understand that false appeals may result in account restrictions and that 
                all appeals are reviewed by security professionals. <span class="text-danger">*</span>
              </label>
            </div>
          </div>

          <!-- Submit Button -->
          <div class="d-grid">
            <button
              type="submit"
              class="btn btn-primary btn-lg"
              :disabled="!isFormValid || isSubmitting"
            >
              <span v-if="isSubmitting" class="spinner-border spinner-border-sm me-2"></span>
              <i v-else class="bi bi-send me-2"></i>
              {{ isSubmitting ? 'Submitting Appeal...' : 'Submit Appeal' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Success Message -->
    <div v-if="submissionSuccess" class="alert alert-success mt-4">
      <div class="d-flex align-items-center">
        <i class="bi bi-check-circle-fill me-3 fs-4"></i>
        <div>
          <h6 class="alert-heading mb-1">Appeal Submitted Successfully!</h6>
          <p class="mb-0">
            Your appeal has been submitted and is awaiting administrator review. 
            You can check the status in "My Appeals" section.
          </p>
          <small class="text-muted">
            Appeal ID: {{ appealId }} | Estimated review time: 2-3 business days
          </small>
        </div>
      </div>
    </div>

    <!-- Error Message -->
    <div v-if="submissionError" class="alert alert-danger mt-4">
      <i class="bi bi-exclamation-triangle me-2"></i>
      {{ submissionError }}
    </div>

    <!-- Guidelines Panel -->
    <div class="guidelines-panel card mt-4">
      <div class="card-header">
        <h6 class="card-title mb-0">
          <i class="bi bi-lightbulb me-2"></i>
          Appeal Guidelines
        </h6>
      </div>
      <div class="card-body">
        <div class="row">
          <div class="col-md-6">
            <h6 class="text-success">✓ Good Appeal Practices</h6>
            <ul class="list-unstyled text-sm">
              <li><i class="bi bi-check text-success me-2"></i>Provide specific, detailed reasoning</li>
              <li><i class="bi bi-check text-success me-2"></i>Include evidence when possible</li>
              <li><i class="bi bi-check text-success me-2"></i>Be honest and transparent</li>
              <li><i class="bi bi-check text-success me-2"></i>Check domain spelling carefully</li>
            </ul>
          </div>
          <div class="col-md-6">
            <h6 class="text-danger">✗ Avoid These Mistakes</h6>
            <ul class="list-unstyled text-sm">
              <li><i class="bi bi-x text-danger me-2"></i>Vague or generic explanations</li>
              <li><i class="bi bi-x text-danger me-2"></i>Submitting without evidence</li>
              <li><i class="bi bi-x text-danger me-2"></i>Appeals for obviously malicious sites</li>
              <li><i class="bi bi-x text-danger me-2"></i>Repeated identical appeals</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useSecurityStore } from '@/stores/securityStore'
import type { AppealRequest, AppealType } from '@/types/appeal'

// Store
const securityStore = useSecurityStore()

// Reactive state
const appealType = ref<AppealType>('review_request' as AppealType)
const formData = ref<AppealRequest>({
  domain: '',
  appeal_type: 'review_request' as AppealType,
  reason: ''
})
const misclassificationTypes = ref<string[]>([])
const uploadedFiles = ref<File[]>([])
const agreeToTerms = ref(false)
const isSubmitting = ref(false)
const submissionSuccess = ref(false)
const submissionError = ref('')
const appealId = ref('')

// Validation state
const domainError = ref('')
const reasonError = ref('')

// Computed properties
const isFormValid = computed(() => {
  return formData.value.domain.trim() &&
         formData.value.reason.trim().length >= 10 &&
         agreeToTerms.value &&
         !domainError.value &&
         !reasonError.value
})

// Validation methods
const validateDomain = (): void => {
  const domain = formData.value.domain.trim()
  domainError.value = ''
  
  if (!domain) {
    domainError.value = 'Domain is required'
    return
  }
  
  // Basic domain validation
  const domainRegex = /^[a-zA-Z0-9][a-zA-Z0-9-]{0,61}[a-zA-Z0-9]?\.?[a-zA-Z]{2,}$/
  const urlRegex = /^https?:\/\/.+/
  
  if (!domainRegex.test(domain) && !urlRegex.test(domain)) {
    domainError.value = 'Please enter a valid domain or URL'
  }
}

const validateReason = (): void => {
  const reason = formData.value.reason.trim()
  reasonError.value = ''
  
  if (!reason) {
    reasonError.value = 'Reason is required'
    return
  }
  
  if (reason.length < 10) {
    reasonError.value = 'Please provide at least 10 characters'
    return
  }
  
  if (reason.length > 1000) {
    reasonError.value = 'Reason cannot exceed 1000 characters'
  }
}

// File handling
const handleFileUpload = (event: Event): void => {
  const target = event.target as HTMLInputElement
  if (target.files) {
    const newFiles = Array.from(target.files)
    
    // Validate file size (5MB max)
    const maxSize = 5 * 1024 * 1024 // 5MB
    const validFiles = newFiles.filter(file => {
      if (file.size > maxSize) {
        submissionError.value = `File ${file.name} exceeds 5MB limit`
        return false
      }
      return true
    })
    
    uploadedFiles.value = [...uploadedFiles.value, ...validFiles]
  }
}

const removeFile = (index: number): void => {
  uploadedFiles.value.splice(index, 1)
}

// Form submission
const submitAppeal = async (): Promise<void> => {
  if (!isFormValid.value) return
  
  isSubmitting.value = true
  submissionError.value = ''
  submissionSuccess.value = false
  
  try {
    // Update form data with current appeal type
    formData.value.appeal_type = appealType.value
    
    // TODO: Handle file uploads
    // For now, we'll just submit the text data
    
    const response = await securityStore.submitAppeal(formData.value)
    
    if (response) {
      submissionSuccess.value = true
      appealId.value = response.appeal_id || 'TEMP_ID'
      
      // Reset form
      resetForm()
    }
  } catch (error: any) {
    submissionError.value = error.response?.data?.error?.message || 'Failed to submit appeal'
  } finally {
    isSubmitting.value = false
  }
}

const resetForm = (): void => {
  formData.value = {
    domain: '',
    appeal_type: appealType.value,
    reason: ''
  }
  misclassificationTypes.value = []
  uploadedFiles.value = []
  agreeToTerms.value = false
  domainError.value = ''
  reasonError.value = ''
}

// Watch appeal type changes
const updateAppealType = (): void => {
  formData.value.appeal_type = appealType.value
}

// Watch for appeal type changes
const watchAppealType = computed(() => appealType.value)
watchAppealType && updateAppealType()
</script>

<style scoped>
.appeal-form {
  max-width: 800px;
  margin: 0 auto;
}

.appeal-option {
  border: 2px solid #e9ecef;
  border-radius: 0.5rem;
  padding: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
  height: 100%;
}

.appeal-option:hover {
  border-color: #6c757d;
  background-color: #f8f9fa;
}

.appeal-option.active {
  border-color: #0d6efd;
  background-color: #e7f3ff;
}

.appeal-option-label {
  cursor: pointer;
  margin: 0;
  width: 100%;
}

.option-header {
  display: flex;
  align-items-center;
  margin-bottom: 0.5rem;
}

.option-header i {
  font-size: 1.5rem;
  margin-right: 0.5rem;
}

.option-description {
  color: #6c757d;
  font-size: 0.9rem;
  margin: 0;
  line-height: 1.4;
}

.character-count {
  font-weight: 500;
  color: #6c757d;
}

.uploaded-files {
  background-color: #f8f9fa;
  border-radius: 0.25rem;
  padding: 0.5rem;
}

.guidelines-panel {
  background-color: #f8f9fa;
  border: 1px solid #dee2e6;
}

.guidelines-panel .card-header {
  background-color: #e9ecef;
}

.text-sm {
  font-size: 0.9rem;
}

.alert-heading {
  font-weight: 600;
}

.form-check-input:checked + .appeal-option-label {
  color: #0d6efd;
}

.invalid-feedback {
  display: block;
}
</style> 