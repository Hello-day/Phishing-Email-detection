/**
 * Local Model Service
 * Handles local AI model integration for real-time threat detection
 */

import type { LocalModelResult } from '@/types/ai/analysis'
import { apiClient } from '../ApiClient'

export interface LocalModelConfig {
  endpoint: string
  timeout: number
  batchSize: number
  confidenceThreshold: number
  modelVersion: string
}

export class LocalModelService {
  private config: LocalModelConfig
  private isAvailable: boolean = false
  private lastHealthCheck: Date | null = null

  constructor() {
    this.config = {
      endpoint: '/ai/local/analyze',
      timeout: 5000, // 5 seconds for local model
      batchSize: 1,
      confidenceThreshold: 0.5,
      modelVersion: 'security-bert-v2'
    }
    
    this.checkHealth()
  }

  /**
   * Analyze email content for risk using local model
   */
  async analyzeRisk(content: string): Promise<LocalModelResult> {
    if (!this.isAvailable) {
      throw new Error('Local model is not available')
    }

    const startTime = Date.now()

    try {
      const response = await apiClient.post(this.config.endpoint, {
        content,
        model_version: this.config.modelVersion,
        confidence_threshold: this.config.confidenceThreshold
      }, {
        timeout: this.config.timeout
      })

      const processingTime = Date.now() - startTime

      return {
        riskScore: response.risk_score || 0,
        threatCategories: response.threat_categories || [],
        confidence: response.confidence || 0,
        processingTime,
        modelVersion: this.config.modelVersion,
        features: response.features || {}
      }
    } catch (error: any) {
      console.error('Local model analysis failed:', error)
      
      // Mark as unavailable if connection fails
      if (error.code === 'ECONNREFUSED' || error.response?.status >= 500) {
        this.isAvailable = false
      }
      
      throw new Error(`Local model analysis failed: ${error.message}`)
    }
  }

  /**
   * Batch analyze multiple emails
   */
  async analyzeBatch(contents: string[]): Promise<LocalModelResult[]> {
    if (!this.isAvailable) {
      throw new Error('Local model is not available')
    }

    const batches = this.chunkArray(contents, this.config.batchSize)
    const results: LocalModelResult[] = []

    for (const batch of batches) {
      try {
        const batchResults = await Promise.all(
          batch.map(content => this.analyzeRisk(content))
        )
        results.push(...batchResults)
      } catch (error) {
        console.error('Batch analysis failed:', error)
        // Continue with remaining batches
      }
    }

    return results
  }

  /**
   * Check local model health and availability
   */
  async checkHealth(): Promise<boolean> {
    try {
      const response = await apiClient.get('/ai/local/health', {
        timeout: 3000
      })

      this.isAvailable = response.status === 'healthy'
      this.lastHealthCheck = new Date()
      
      if (response.model_info) {
        this.config.modelVersion = response.model_info.version || this.config.modelVersion
      }

      return this.isAvailable
    } catch (error) {
      console.warn('Local model health check failed:', error)
      this.isAvailable = false
      this.lastHealthCheck = new Date()
      return false
    }
  }

  /**
   * Get local model performance metrics
   */
  async getPerformanceMetrics(): Promise<any> {
    if (!this.isAvailable) {
      return null
    }

    try {
      const response = await apiClient.get('/ai/local/metrics')
      return response
    } catch (error) {
      console.error('Failed to get local model metrics:', error)
      return null
    }
  }

  /**
   * Update local model configuration
   */
  updateConfig(newConfig: Partial<LocalModelConfig>): void {
    this.config = { ...this.config, ...newConfig }
  }

  /**
   * Get current configuration
   */
  getConfig(): LocalModelConfig {
    return { ...this.config }
  }

  /**
   * Check if local model is available
   */
  isModelAvailable(): boolean {
    return this.isAvailable
  }

  /**
   * Get last health check timestamp
   */
  getLastHealthCheck(): Date | null {
    return this.lastHealthCheck
  }

  /**
   * Force refresh model availability
   */
  async refreshAvailability(): Promise<boolean> {
    return await this.checkHealth()
  }

  /**
   * Test local model with sample data
   */
  async testModel(testContent?: string): Promise<any> {
    const sampleContent = testContent || `
      Subject: Urgent: Verify Your Account
      
      Dear Customer,
      
      Your account has been temporarily suspended due to suspicious activity.
      Please click the link below to verify your identity immediately:
      
      http://suspicious-site.com/verify
      
      If you do not verify within 24 hours, your account will be permanently closed.
      
      Best regards,
      Security Team
    `

    try {
      const result = await this.analyzeRisk(sampleContent)
      return {
        success: true,
        result,
        message: 'Local model test completed successfully'
      }
    } catch (error: any) {
      return {
        success: false,
        error: error.message,
        message: 'Local model test failed'
      }
    }
  }

  /**
   * Get model information and capabilities
   */
  async getModelInfo(): Promise<any> {
    try {
      const response = await apiClient.get('/ai/local/info')
      return response
    } catch (error) {
      console.error('Failed to get local model info:', error)
      return {
        name: 'Local Security Model',
        version: this.config.modelVersion,
        capabilities: ['threat_detection', 'risk_scoring'],
        status: this.isAvailable ? 'available' : 'unavailable'
      }
    }
  }

  /**
   * Private helper methods
   */
  private chunkArray<T>(array: T[], chunkSize: number): T[][] {
    const chunks: T[][] = []
    for (let i = 0; i < array.length; i += chunkSize) {
      chunks.push(array.slice(i, i + chunkSize))
    }
    return chunks
  }

  /**
   * Validate email content before analysis
   */
  private validateContent(content: string): boolean {
    if (!content || typeof content !== 'string') {
      return false
    }
    
    if (content.length < 10) {
      return false
    }
    
    if (content.length > 50000) {
      return false
    }
    
    return true
  }

  /**
   * Preprocess content for local model
   */
  private preprocessContent(content: string): string {
    // Remove excessive whitespace
    content = content.replace(/\s+/g, ' ').trim()
    
    // Normalize line endings
    content = content.replace(/\r\n/g, '\n').replace(/\r/g, '\n')
    
    // Remove potentially problematic characters
    content = content.replace(/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/g, '')
    
    return content
  }

  /**
   * Extract features for analysis
   */
  private extractFeatures(content: string): Record<string, number> {
    const features: Record<string, number> = {}
    
    // Basic text features
    features.length = content.length
    features.word_count = content.split(/\s+/).length
    features.line_count = content.split('\n').length
    
    // Suspicious patterns
    features.urgent_words = (content.match(/urgent|immediate|asap|quickly/gi) || []).length
    features.financial_words = (content.match(/money|payment|bank|credit|account/gi) || []).length
    features.action_words = (content.match(/click|download|verify|confirm|update/gi) || []).length
    features.threat_words = (content.match(/suspend|close|expire|limited|restricted/gi) || []).length
    
    // URL and link analysis
    features.url_count = (content.match(/https?:\/\/[^\s]+/gi) || []).length
    features.suspicious_domains = (content.match(/\.tk|\.ml|\.ga|\.cf/gi) || []).length
    
    return features
  }
}
