/**
 * EmailAnalyzer Component Tests
 * Tests for the main email analysis interface
 */

import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import EmailAnalyzer from '@/components/security/EmailAnalyzer.vue'
import { useAuthStore } from '@/stores/authStore'
import { useSecurityStore } from '@/stores/securityStore'

describe('EmailAnalyzer', () => {
  let wrapper: any
  let authStore: any
  let securityStore: any

  beforeEach(() => {
    setActivePinia(createPinia())
    authStore = useAuthStore()
    securityStore = useSecurityStore()
    
    // Mock authenticated user
    authStore.user = global.createMockUser()
    authStore.token = 'mock-token'
  })

  afterEach(() => {
    if (wrapper) {
      wrapper.unmount()
    }
  })

  describe('Component Rendering', () => {
    it('renders the email analyzer interface', () => {
      wrapper = mount(EmailAnalyzer)
      
      expect(wrapper.find('h2').text()).toContain('Email Security Analysis')
      expect(wrapper.find('textarea#emailContent').exists()).toBe(true)
      expect(wrapper.find('button[type="submit"]').exists()).toBe(true)
    })

    it('displays character count for email content', async () => {
      wrapper = mount(EmailAnalyzer)
      const textarea = wrapper.find('textarea#emailContent')
      
      await textarea.setValue('Test email content')
      
      expect(wrapper.text()).toContain('Character count: 18 / 50,000')
    })

    it('shows analysis options', () => {
      wrapper = mount(EmailAnalyzer)
      
      expect(wrapper.find('input#includeExplanation').exists()).toBe(true)
      expect(wrapper.find('select').exists()).toBe(true)
    })
  })

  describe('Form Validation', () => {
    beforeEach(() => {
      wrapper = mount(EmailAnalyzer)
    })

    it('disables submit button when content is empty', () => {
      const submitButton = wrapper.find('button[type="submit"]')
      expect(submitButton.attributes('disabled')).toBeDefined()
    })

    it('enables submit button when content is provided', async () => {
      const textarea = wrapper.find('textarea#emailContent')
      await textarea.setValue('Test email content for analysis')
      
      const submitButton = wrapper.find('button[type="submit"]')
      expect(submitButton.attributes('disabled')).toBeUndefined()
    })

    it('validates minimum content length', async () => {
      const textarea = wrapper.find('textarea#emailContent')
      await textarea.setValue('short')
      
      const submitButton = wrapper.find('button[type="submit"]')
      expect(submitButton.attributes('disabled')).toBeDefined()
    })

    it('validates maximum content length', async () => {
      const textarea = wrapper.find('textarea#emailContent')
      const longContent = 'a'.repeat(50001)
      await textarea.setValue(longContent)
      
      expect(wrapper.text()).toContain('Content too long')
    })
  })

  describe('Email Analysis', () => {
    beforeEach(() => {
      wrapper = mount(EmailAnalyzer)
      
      // Mock analysis service
      securityStore.analyzeEmail = vi.fn().mockResolvedValue(
        global.createMockAnalysisResult()
      )
    })

    it('submits email for analysis', async () => {
      const textarea = wrapper.find('textarea#emailContent')
      await textarea.setValue('Suspicious email content with urgent action required')
      
      const form = wrapper.find('form')
      await form.trigger('submit.prevent')
      
      expect(securityStore.analyzeEmail).toHaveBeenCalledWith({
        content: 'Suspicious email content with urgent action required',
        includeExplanation: true,
        analysisType: 'detailed'
      })
    })

    it('displays loading state during analysis', async () => {
      securityStore.analyzeEmail = vi.fn().mockImplementation(
        () => new Promise(resolve => setTimeout(resolve, 100))
      )
      
      const textarea = wrapper.find('textarea#emailContent')
      await textarea.setValue('Test content')
      
      const form = wrapper.find('form')
      await form.trigger('submit.prevent')
      
      expect(wrapper.find('.spinner-border').exists()).toBe(true)
      expect(wrapper.find('button[type="submit"]').text()).toContain('Analyzing...')
    })

    it('displays analysis results', async () => {
      const mockResult = global.createMockAnalysisResult({
        riskLevel: 'high',
        riskScore: 0.8,
        keywords: ['urgent', 'suspicious']
      })
      
      securityStore.analyzeEmail = vi.fn().mockResolvedValue(mockResult)
      
      const textarea = wrapper.find('textarea#emailContent')
      await textarea.setValue('Test content')
      
      const form = wrapper.find('form')
      await form.trigger('submit.prevent')
      
      await wrapper.vm.$nextTick()
      
      expect(wrapper.text()).toContain('HIGH')
      expect(wrapper.text()).toContain('80%')
      expect(wrapper.text()).toContain('urgent')
      expect(wrapper.text()).toContain('suspicious')
    })

    it('handles analysis errors gracefully', async () => {
      securityStore.analyzeEmail = vi.fn().mockRejectedValue(
        new Error('Analysis failed')
      )
      
      const textarea = wrapper.find('textarea#emailContent')
      await textarea.setValue('Test content')
      
      const form = wrapper.find('form')
      await form.trigger('submit.prevent')
      
      await wrapper.vm.$nextTick()
      
      expect(wrapper.find('.alert-danger').exists()).toBe(true)
      expect(wrapper.text()).toContain('Analysis failed')
    })
  })

  describe('Analysis History', () => {
    beforeEach(() => {
      wrapper = mount(EmailAnalyzer)
      
      // Mock analysis history
      securityStore.analysisHistory = [
        global.createMockAnalysisResult({ id: '1', riskLevel: 'high' }),
        global.createMockAnalysisResult({ id: '2', riskLevel: 'low' })
      ]
    })

    it('displays recent analysis history', () => {
      expect(wrapper.text()).toContain('Recent Analysis')
      expect(wrapper.findAll('.analysis-history-item')).toHaveLength(2)
    })

    it('allows viewing previous analysis details', async () => {
      const historyItem = wrapper.find('.analysis-history-item')
      await historyItem.trigger('click')
      
      expect(wrapper.find('.analysis-details').exists()).toBe(true)
    })

    it('shows empty state when no history exists', async () => {
      securityStore.analysisHistory = []
      await wrapper.vm.$nextTick()
      
      expect(wrapper.text()).toContain('No recent analyses')
    })
  })

  describe('Accessibility', () => {
    beforeEach(() => {
      wrapper = mount(EmailAnalyzer)
    })

    it('has proper ARIA labels', () => {
      const textarea = wrapper.find('textarea#emailContent')
      expect(textarea.attributes('aria-label')).toBeDefined()
      
      const submitButton = wrapper.find('button[type="submit"]')
      expect(submitButton.attributes('aria-describedby')).toBeDefined()
    })

    it('supports keyboard navigation', async () => {
      const textarea = wrapper.find('textarea#emailContent')
      await textarea.trigger('keydown.tab')
      
      const checkbox = wrapper.find('input#includeExplanation')
      expect(document.activeElement).toBe(checkbox.element)
    })

    it('announces analysis results to screen readers', async () => {
      const mockResult = global.createMockAnalysisResult({ riskLevel: 'high' })
      securityStore.analyzeEmail = vi.fn().mockResolvedValue(mockResult)
      
      const textarea = wrapper.find('textarea#emailContent')
      await textarea.setValue('Test content')
      
      const form = wrapper.find('form')
      await form.trigger('submit.prevent')
      
      await wrapper.vm.$nextTick()
      
      const announcement = wrapper.find('[aria-live="polite"]')
      expect(announcement.exists()).toBe(true)
      expect(announcement.text()).toContain('Analysis complete')
    })
  })

  describe('Integration with AI Services', () => {
    beforeEach(() => {
      wrapper = mount(EmailAnalyzer)
    })

    it('passes correct parameters to AI orchestrator', async () => {
      const textarea = wrapper.find('textarea#emailContent')
      await textarea.setValue('Test email content')
      
      const explanationCheckbox = wrapper.find('input#includeExplanation')
      await explanationCheckbox.setChecked(false)
      
      const analysisSelect = wrapper.find('select')
      await analysisSelect.setValue('concise')
      
      const form = wrapper.find('form')
      await form.trigger('submit.prevent')
      
      expect(securityStore.analyzeEmail).toHaveBeenCalledWith({
        content: 'Test email content',
        includeExplanation: false,
        analysisType: 'concise'
      })
    })

    it('handles different analysis types', async () => {
      const analysisTypes = ['detailed', 'concise', 'structured']
      
      for (const type of analysisTypes) {
        const textarea = wrapper.find('textarea#emailContent')
        await textarea.setValue('Test content')
        
        const select = wrapper.find('select')
        await select.setValue(type)
        
        const form = wrapper.find('form')
        await form.trigger('submit.prevent')
        
        expect(securityStore.analyzeEmail).toHaveBeenCalledWith(
          expect.objectContaining({ analysisType: type })
        )
      }
    })
  })
})
