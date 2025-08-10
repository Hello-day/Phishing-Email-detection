/**
 * API Model Service
 * Handles external AI API integration for Chain-of-Thought explanations
 */

import type { APIModelResult } from '@/types/ai/analysis'
import { apiClient } from '../ApiClient'

export interface APIModelConfig {
  provider: 'openai' | 'anthropic' | 'azure' | 'custom'
  model: string
  maxTokens: number
  temperature: number
  timeout: number
  rateLimitPerMinute: number
}

export interface ExplanationRequest {
  content: string
  riskData?: any
  priority: 'low' | 'medium' | 'high'
  context?: string
}

export class APIModelService {
  private config: APIModelConfig
  private requestCount: number = 0
  private lastResetTime: Date = new Date()
  private isAvailable: boolean = true
  private monthlyUsage: number = 0
  private monthlyCost: number = 0

  constructor() {
    this.config = {
      provider: 'openai',
      model: 'gpt-4',
      maxTokens: 1000,
      temperature: 0.3,
      timeout: 30000, // 30 seconds for API calls
      rateLimitPerMinute: 60
    }
  }

  /**
   * Generate Chain-of-Thought explanation for email analysis
   */
  async generateExplanation(request: ExplanationRequest): Promise<APIModelResult> {
    if (!this.isAvailable) {
      throw new Error('API model is not available')
    }

    if (!this.checkRateLimit()) {
      throw new Error('Rate limit exceeded. Please try again later.')
    }

    const startTime = Date.now()

    try {
      const prompt = this.buildExplanationPrompt(request)
      
      const response = await apiClient.post('/ai/api/explain', {
        prompt,
        provider: this.config.provider,
        model: this.config.model,
        max_tokens: this.config.maxTokens,
        temperature: this.config.temperature,
        priority: request.priority
      }, {
        timeout: this.config.timeout
      })

      const processingTime = Date.now() - startTime
      const tokensUsed = response.usage?.total_tokens || 0
      const cost = this.calculateCost(tokensUsed)

      this.updateUsageStats(tokensUsed, cost)

      return {
        explanation: response.explanation || '',
        reasoning: response.reasoning || [],
        confidence: response.confidence || 0.8,
        tokensUsed,
        cost,
        provider: this.config.provider,
        modelName: this.config.model,
        processingTime
      }
    } catch (error: any) {
      console.error('API model explanation failed:', error)
      
      // Handle specific API errors
      if (error.response?.status === 429) {
        throw new Error('API rate limit exceeded. Please try again later.')
      } else if (error.response?.status === 401) {
        this.isAvailable = false
        throw new Error('API authentication failed. Please check your API key.')
      } else if (error.response?.status >= 500) {
        throw new Error('API service is temporarily unavailable.')
      }
      
      throw new Error(`API model explanation failed: ${error.message}`)
    }
  }

  /**
   * Generate detailed security analysis with CoT reasoning
   */
  async generateSecurityAnalysis(content: string, riskScore?: number): Promise<APIModelResult> {
    const request: ExplanationRequest = {
      content,
      riskData: { riskScore },
      priority: riskScore && riskScore > 0.7 ? 'high' : 'medium',
      context: 'security_analysis'
    }

    return await this.generateExplanation(request)
  }

  /**
   * Generate appeal decision support analysis
   */
  async generateAppealAnalysis(
    appealContent: string, 
    originalAnalysis: any, 
    historicalData?: any
  ): Promise<APIModelResult> {
    const request: ExplanationRequest = {
      content: appealContent,
      riskData: { originalAnalysis, historicalData },
      priority: 'medium',
      context: 'appeal_analysis'
    }

    return await this.generateExplanation(request)
  }

  /**
   * Check API model health and availability
   */
  async checkHealth(): Promise<boolean> {
    try {
      const response = await apiClient.get('/ai/api/health', {
        timeout: 5000
      })

      this.isAvailable = response.status === 'healthy'
      
      if (response.usage_info) {
        this.monthlyUsage = response.usage_info.monthly_tokens || 0
        this.monthlyCost = response.usage_info.monthly_cost || 0
      }

      return this.isAvailable
    } catch (error) {
      console.warn('API model health check failed:', error)
      this.isAvailable = false
      return false
    }
  }

  /**
   * Get API model usage statistics
   */
  async getUsageStats(): Promise<any> {
    try {
      const response = await apiClient.get('/ai/api/usage')
      return {
        monthlyTokens: response.monthly_tokens || this.monthlyUsage,
        monthlyCost: response.monthly_cost || this.monthlyCost,
        dailyRequests: response.daily_requests || 0,
        rateLimitRemaining: response.rate_limit_remaining || 0,
        ...response
      }
    } catch (error) {
      console.error('Failed to get API usage stats:', error)
      return {
        monthlyTokens: this.monthlyUsage,
        monthlyCost: this.monthlyCost,
        dailyRequests: 0,
        rateLimitRemaining: 0
      }
    }
  }

  /**
   * Update API model configuration
   */
  updateConfig(newConfig: Partial<APIModelConfig>): void {
    this.config = { ...this.config, ...newConfig }
  }

  /**
   * Get current configuration
   */
  getConfig(): APIModelConfig {
    return { ...this.config }
  }

  /**
   * Check if API model is available
   */
  isModelAvailable(): boolean {
    return this.isAvailable
  }

  /**
   * Test API model with sample data
   */
  async testModel(testContent?: string): Promise<any> {
    const sampleContent = testContent || `
      Subject: Account Security Alert
      
      We detected unusual activity on your account. Please verify your identity
      by clicking the link below within 24 hours to prevent account suspension.
    `

    try {
      const result = await this.generateExplanation({
        content: sampleContent,
        priority: 'medium'
      })
      
      return {
        success: true,
        result,
        message: 'API model test completed successfully'
      }
    } catch (error: any) {
      return {
        success: false,
        error: error.message,
        message: 'API model test failed'
      }
    }
  }

  /**
   * Private helper methods
   */
  private buildExplanationPrompt(request: ExplanationRequest): string {
    let prompt = ''

    switch (request.context) {
      case 'security_analysis':
        prompt = this.buildSecurityAnalysisPrompt(request)
        break
      case 'appeal_analysis':
        prompt = this.buildAppealAnalysisPrompt(request)
        break
      default:
        prompt = this.buildDefaultExplanationPrompt(request)
    }

    return prompt
  }

  private buildSecurityAnalysisPrompt(request: ExplanationRequest): string {
    return `
Analyze the following email for security threats and provide a detailed Chain-of-Thought explanation:

EMAIL CONTENT:
${request.content}

${request.riskData?.riskScore ? `RISK SCORE: ${request.riskData.riskScore}` : ''}

Please provide:
1. A clear summary of the security assessment
2. Step-by-step reasoning for your analysis
3. Specific threat indicators identified
4. Confidence level in your assessment
5. Recommended actions

Focus on explaining WHY certain elements are suspicious and HOW they relate to common phishing patterns.
`
  }

  private buildAppealAnalysisPrompt(request: ExplanationRequest): string {
    return `
Analyze this user appeal for a security decision and provide decision support:

APPEAL CONTENT:
${request.content}

ORIGINAL ANALYSIS:
${JSON.stringify(request.riskData?.originalAnalysis, null, 2)}

Please provide:
1. Assessment of the appeal's validity
2. Analysis of the original security decision
3. Consideration of user's reasoning
4. Recommendation for appeal resolution
5. Risk assessment if appeal is approved

Be objective and consider both security requirements and user experience.
`
  }

  private buildDefaultExplanationPrompt(request: ExplanationRequest): string {
    return `
Provide a Chain-of-Thought analysis of the following email content:

EMAIL CONTENT:
${request.content}

Please explain your reasoning step-by-step, identifying any security concerns and providing clear explanations for your assessment.
`
  }

  private checkRateLimit(): boolean {
    const now = new Date()
    const timeDiff = now.getTime() - this.lastResetTime.getTime()
    
    // Reset counter every minute
    if (timeDiff >= 60000) {
      this.requestCount = 0
      this.lastResetTime = now
    }
    
    if (this.requestCount >= this.config.rateLimitPerMinute) {
      return false
    }
    
    this.requestCount++
    return true
  }

  private calculateCost(tokens: number): number {
    // Cost calculation based on provider and model
    const costPerToken = this.getCostPerToken()
    return tokens * costPerToken
  }

  private getCostPerToken(): number {
    // Simplified cost calculation - should be updated with actual pricing
    switch (this.config.provider) {
      case 'openai':
        return this.config.model.includes('gpt-4') ? 0.00003 : 0.000002
      case 'anthropic':
        return 0.000008
      default:
        return 0.000001
    }
  }

  private updateUsageStats(tokens: number, cost: number): void {
    this.monthlyUsage += tokens
    this.monthlyCost += cost
  }
}
