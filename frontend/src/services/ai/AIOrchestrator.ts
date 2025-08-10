/**
 * AI Model Orchestrator Service
 * Central coordination service for AI model routing and task management
 */

import type { 
  EmailAnalysisResult,
  ChainOfThoughtAnalysis,
  ModelAnalysisMetadata,
  LocalModelResult,
  APIModelResult
} from '@/types/ai/analysis'
import type { ModelConfiguration } from '@/types/ai/models'
import { LocalModelService } from './LocalModelService'
import { APIModelService } from './APIModelService'
import { FallbackService } from './FallbackService'
import { apiClient } from '../ApiClient'

export interface AnalysisRequest {
  content: string
  subject?: string
  sender?: string
  includeExplanation?: boolean
  priority?: 'low' | 'medium' | 'high'
}

export interface OrchestrationStrategy {
  useLocalModel: boolean
  useAPIModel: boolean
  fallbackEnabled: boolean
  processingMode: 'LOCAL_ONLY' | 'API_ONLY' | 'HYBRID' | 'FALLBACK'
}

export class AIOrchestrator {
  private localModelService: LocalModelService
  private apiModelService: APIModelService
  private fallbackService: FallbackService
  private currentStrategy: OrchestrationStrategy

  constructor() {
    this.localModelService = new LocalModelService()
    this.apiModelService = new APIModelService()
    this.fallbackService = new FallbackService()
    
    // Default hybrid strategy
    this.currentStrategy = {
      useLocalModel: true,
      useAPIModel: true,
      fallbackEnabled: true,
      processingMode: 'HYBRID'
    }
  }

  /**
   * Main email analysis orchestration method
   */
  async analyzeEmail(request: AnalysisRequest): Promise<EmailAnalysisResult> {
    const startTime = Date.now()
    let localResult: LocalModelResult | undefined
    let apiResult: APIModelResult | undefined
    let processingStrategy = this.currentStrategy.processingMode
    let totalCost = 0

    try {
      // Step 1: Local model analysis (risk detection)
      if (this.currentStrategy.useLocalModel) {
        try {
          localResult = await this.localModelService.analyzeRisk(request.content)
        } catch (error) {
          console.warn('Local model analysis failed:', error)
          if (!this.currentStrategy.fallbackEnabled) {
            throw error
          }
        }
      }

      // Step 2: API model analysis (Chain-of-Thought explanation)
      if (this.currentStrategy.useAPIModel && request.includeExplanation !== false) {
        try {
          const explanationRequest = {
            content: request.content,
            riskData: localResult,
            priority: request.priority || 'medium'
          }
          
          apiResult = await this.apiModelService.generateExplanation(explanationRequest)
          totalCost += apiResult.cost || 0
        } catch (error) {
          console.warn('API model analysis failed:', error)
          if (!this.currentStrategy.fallbackEnabled) {
            throw error
          }
        }
      }

      // Step 3: Fallback handling if both models failed
      if (!localResult && !apiResult) {
        if (this.currentStrategy.fallbackEnabled) {
          const fallbackResult = await this.fallbackService.generateFallbackAnalysis(request.content)
          processingStrategy = 'FALLBACK'
          
          return {
            id: this.generateAnalysisId(),
            content: request.content,
            riskLevel: fallbackResult.riskLevel,
            riskScore: fallbackResult.riskScore,
            analysis: fallbackResult.analysis,
            keywords: fallbackResult.keywords,
            recommendations: fallbackResult.recommendations,
            analyzedAt: new Date(),
            userId: '', // Will be set by calling component
            modelMetadata: {
              processingStrategy,
              totalProcessingTime: Date.now() - startTime,
              costEstimate: 0
            }
          }
        } else {
          throw new Error('All AI models failed and fallback is disabled')
        }
      }

      // Step 4: Combine results from local and API models
      const combinedResult = this.combineAnalysisResults(
        localResult,
        apiResult,
        request.content,
        startTime,
        processingStrategy,
        totalCost
      )

      return combinedResult

    } catch (error) {
      console.error('AI orchestration failed:', error)
      
      // Final fallback attempt
      if (this.currentStrategy.fallbackEnabled) {
        const fallbackResult = await this.fallbackService.generateFallbackAnalysis(request.content)
        processingStrategy = 'FALLBACK'
        
        return {
          id: this.generateAnalysisId(),
          content: request.content,
          riskLevel: fallbackResult.riskLevel,
          riskScore: fallbackResult.riskScore,
          analysis: fallbackResult.analysis,
          keywords: fallbackResult.keywords,
          recommendations: fallbackResult.recommendations,
          analyzedAt: new Date(),
          userId: '',
          modelMetadata: {
            processingStrategy,
            totalProcessingTime: Date.now() - startTime,
            costEstimate: 0
          }
        }
      }
      
      throw error
    }
  }

  /**
   * Generate Chain-of-Thought explanation for existing analysis
   */
  async generateExplanation(analysisId: string, riskData: any): Promise<ChainOfThoughtAnalysis> {
    if (!this.currentStrategy.useAPIModel) {
      throw new Error('API model is disabled')
    }

    try {
      const apiResult = await this.apiModelService.generateExplanation({
        content: '', // Will be retrieved by API
        riskData,
        priority: 'medium'
      })

      return {
        summary: apiResult.explanation,
        reasoning: apiResult.reasoning || [],
        confidence: apiResult.confidence,
        keyIndicators: this.extractKeyIndicators(apiResult.explanation),
        riskFactors: [],
        generatedBy: 'API_MODEL',
        modelVersion: 'gpt-4',
        processingTime: apiResult.processingTime
      }
    } catch (error) {
      if (this.currentStrategy.fallbackEnabled) {
        return await this.fallbackService.generateFallbackExplanation(riskData)
      }
      throw error
    }
  }

  /**
   * Get current model status and health
   */
  async getModelStatus(): Promise<any> {
    try {
      const response = await apiClient.get('/models/status')
      return response
    } catch (error) {
      console.error('Failed to get model status:', error)
      return {
        localModel: { available: false, error: 'Connection failed' },
        apiModel: { available: false, error: 'Connection failed' }
      }
    }
  }

  /**
   * Update orchestration strategy
   */
  updateStrategy(strategy: Partial<OrchestrationStrategy>): void {
    this.currentStrategy = { ...this.currentStrategy, ...strategy }
    
    // Update processing mode based on enabled models
    if (strategy.useLocalModel && strategy.useAPIModel) {
      this.currentStrategy.processingMode = 'HYBRID'
    } else if (strategy.useLocalModel) {
      this.currentStrategy.processingMode = 'LOCAL_ONLY'
    } else if (strategy.useAPIModel) {
      this.currentStrategy.processingMode = 'API_ONLY'
    }
  }

  /**
   * Switch to specific model configuration
   */
  async switchModel(modelType: 'local' | 'api', enabled: boolean): Promise<void> {
    if (modelType === 'local') {
      this.currentStrategy.useLocalModel = enabled
    } else {
      this.currentStrategy.useAPIModel = enabled
    }
    
    // Update processing mode
    this.updateStrategy({})
  }

  /**
   * Private helper methods
   */
  private combineAnalysisResults(
    localResult: LocalModelResult | undefined,
    apiResult: APIModelResult | undefined,
    content: string,
    startTime: number,
    processingStrategy: string,
    totalCost: number
  ): EmailAnalysisResult {
    // Determine risk level and score
    let riskLevel: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL' = 'LOW'
    let riskScore = 0
    let keywords: string[] = []
    let recommendations: string[] = []

    if (localResult) {
      riskScore = localResult.riskScore
      riskLevel = this.mapRiskScoreToLevel(riskScore)
      keywords = localResult.threatCategories || []
    }

    // Create Chain-of-Thought analysis
    const analysis: ChainOfThoughtAnalysis = {
      summary: apiResult?.explanation || 'Analysis completed using local model',
      reasoning: apiResult?.reasoning || ['Risk assessment based on pattern matching'],
      confidence: localResult?.confidence || apiResult?.confidence || 0.5,
      keyIndicators: keywords,
      riskFactors: [],
      generatedBy: processingStrategy as any,
      modelVersion: localResult?.modelVersion || 'hybrid-v1',
      processingTime: Date.now() - startTime
    }

    // Generate recommendations based on risk level
    recommendations = this.generateRecommendations(riskLevel, keywords)

    return {
      id: this.generateAnalysisId(),
      content,
      riskLevel,
      riskScore,
      analysis,
      keywords,
      recommendations,
      analyzedAt: new Date(),
      userId: '', // Will be set by calling component
      modelMetadata: {
        localModelResult: localResult,
        apiModelResult: apiResult,
        processingStrategy: processingStrategy as any,
        totalProcessingTime: Date.now() - startTime,
        costEstimate: totalCost
      }
    }
  }

  private mapRiskScoreToLevel(score: number): 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL' {
    if (score >= 0.8) return 'CRITICAL'
    if (score >= 0.6) return 'HIGH'
    if (score >= 0.4) return 'MEDIUM'
    return 'LOW'
  }

  private extractKeyIndicators(explanation: string): string[] {
    // Simple keyword extraction from explanation
    const indicators = []
    const patterns = [
      /urgent/gi,
      /suspicious/gi,
      /phishing/gi,
      /malware/gi,
      /scam/gi,
      /fraud/gi
    ]
    
    patterns.forEach(pattern => {
      if (pattern.test(explanation)) {
        indicators.push(pattern.source.replace(/[^a-zA-Z]/g, ''))
      }
    })
    
    return indicators
  }

  private generateRecommendations(riskLevel: string, keywords: string[]): string[] {
    const recommendations = []
    
    switch (riskLevel) {
      case 'CRITICAL':
        recommendations.push('Do not interact with this email')
        recommendations.push('Report to security team immediately')
        recommendations.push('Block sender domain')
        break
      case 'HIGH':
        recommendations.push('Exercise extreme caution')
        recommendations.push('Verify sender through alternative means')
        recommendations.push('Do not click any links')
        break
      case 'MEDIUM':
        recommendations.push('Review email carefully')
        recommendations.push('Verify sender if unexpected')
        break
      case 'LOW':
        recommendations.push('Email appears safe')
        recommendations.push('Standard security practices apply')
        break
    }
    
    return recommendations
  }

  private generateAnalysisId(): string {
    return `analysis_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
  }
}
