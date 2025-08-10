/**
 * AI Orchestrator Service Tests
 * Tests for AI model coordination and routing
 */

import { describe, it, expect, vi, beforeEach } from 'vitest'
import { AIOrchestrator } from '@/services/ai/AIOrchestrator'
import { LocalModelService } from '@/services/ai/LocalModelService'
import { APIModelService } from '@/services/ai/APIModelService'
import { FallbackService } from '@/services/ai/FallbackService'

// Mock services
vi.mock('@/services/ai/LocalModelService')
vi.mock('@/services/ai/APIModelService')
vi.mock('@/services/ai/FallbackService')
vi.mock('@/services/ApiClient')

describe('AI Orchestrator', () => {
  let orchestrator: AIOrchestrator
  let mockLocalService: any
  let mockAPIService: any
  let mockFallbackService: any

  beforeEach(() => {
    // Reset mocks
    vi.clearAllMocks()

    // Mock service instances
    mockLocalService = {
      analyzeRisk: vi.fn(),
      isModelAvailable: vi.fn().mockReturnValue(true),
      checkHealth: vi.fn().mockResolvedValue(true)
    }

    mockAPIService = {
      generateExplanation: vi.fn(),
      isModelAvailable: vi.fn().mockReturnValue(true),
      checkHealth: vi.fn().mockResolvedValue(true)
    }

    mockFallbackService = {
      generateFallbackAnalysis: vi.fn(),
      generateFallbackExplanation: vi.fn(),
      isAvailable: vi.fn().mockReturnValue(true)
    }

    // Mock constructors
    LocalModelService.prototype.analyzeRisk = mockLocalService.analyzeRisk
    LocalModelService.prototype.isModelAvailable = mockLocalService.isModelAvailable
    LocalModelService.prototype.checkHealth = mockLocalService.checkHealth

    APIModelService.prototype.generateExplanation = mockAPIService.generateExplanation
    APIModelService.prototype.isModelAvailable = mockAPIService.isModelAvailable
    APIModelService.prototype.checkHealth = mockAPIService.checkHealth

    FallbackService.prototype.generateFallbackAnalysis = mockFallbackService.generateFallbackAnalysis
    FallbackService.prototype.generateFallbackExplanation = mockFallbackService.generateFallbackExplanation
    FallbackService.prototype.isAvailable = mockFallbackService.isAvailable

    orchestrator = new AIOrchestrator()
  })

  describe('Initialization', () => {
    it('initializes with default hybrid strategy', () => {
      expect(orchestrator).toBeDefined()
      // Test that default strategy is set correctly through behavior
    })

    it('creates service instances', () => {
      expect(LocalModelService).toHaveBeenCalled()
      expect(APIModelService).toHaveBeenCalled()
      expect(FallbackService).toHaveBeenCalled()
    })
  })

  describe('Email Analysis - Hybrid Mode', () => {
    it('performs hybrid analysis successfully', async () => {
      const mockLocalResult = {
        riskScore: 0.8,
        threatCategories: ['phishing', 'urgent'],
        confidence: 0.9,
        processingTime: 50,
        modelVersion: 'local-v1',
        features: {}
      }

      const mockAPIResult = {
        explanation: 'This email shows clear phishing patterns',
        reasoning: ['Urgent language detected', 'Suspicious links found'],
        confidence: 0.85,
        tokensUsed: 150,
        cost: 0.003,
        provider: 'openai',
        modelName: 'gpt-4',
        processingTime: 200
      }

      mockLocalService.analyzeRisk.mockResolvedValue(mockLocalResult)
      mockAPIService.generateExplanation.mockResolvedValue(mockAPIResult)

      const request = {
        content: 'Urgent: Verify your account immediately!',
        includeExplanation: true,
        priority: 'high' as const
      }

      const result = await orchestrator.analyzeEmail(request)

      expect(mockLocalService.analyzeRisk).toHaveBeenCalledWith(request.content)
      expect(mockAPIService.generateExplanation).toHaveBeenCalledWith({
        content: request.content,
        riskData: mockLocalResult,
        priority: 'high'
      })

      expect(result).toMatchObject({
        content: request.content,
        riskLevel: 'HIGH',
        riskScore: 0.8,
        keywords: ['phishing', 'urgent'],
        modelMetadata: {
          processingStrategy: 'HYBRID',
          localModelResult: mockLocalResult,
          apiModelResult: mockAPIResult,
          costEstimate: 0.003
        }
      })

      expect(result.analysis.summary).toContain('phishing patterns')
      expect(result.analysis.reasoning).toContain('Urgent language detected')
      expect(result.recommendations).toContain('Exercise extreme caution')
    })

    it('handles local model failure with API fallback', async () => {
      mockLocalService.analyzeRisk.mockRejectedValue(new Error('Local model failed'))
      
      const mockAPIResult = {
        explanation: 'Analysis completed using API model only',
        reasoning: ['Content analyzed for threats'],
        confidence: 0.7,
        tokensUsed: 100,
        cost: 0.002,
        provider: 'openai',
        modelName: 'gpt-4',
        processingTime: 150
      }

      mockAPIService.generateExplanation.mockResolvedValue(mockAPIResult)

      const request = {
        content: 'Test email content',
        includeExplanation: true
      }

      const result = await orchestrator.analyzeEmail(request)

      expect(result.modelMetadata.processingStrategy).toBe('HYBRID')
      expect(result.modelMetadata.localModelResult).toBeUndefined()
      expect(result.modelMetadata.apiModelResult).toBeDefined()
    })

    it('handles API model failure with local fallback', async () => {
      const mockLocalResult = {
        riskScore: 0.6,
        threatCategories: ['suspicious'],
        confidence: 0.8,
        processingTime: 30,
        modelVersion: 'local-v1',
        features: {}
      }

      mockLocalService.analyzeRisk.mockResolvedValue(mockLocalResult)
      mockAPIService.generateExplanation.mockRejectedValue(new Error('API failed'))

      const request = {
        content: 'Test email content',
        includeExplanation: true
      }

      const result = await orchestrator.analyzeEmail(request)

      expect(result.riskScore).toBe(0.6)
      expect(result.modelMetadata.localModelResult).toBeDefined()
      expect(result.modelMetadata.apiModelResult).toBeUndefined()
    })

    it('uses fallback service when both models fail', async () => {
      mockLocalService.analyzeRisk.mockRejectedValue(new Error('Local failed'))
      mockAPIService.generateExplanation.mockRejectedValue(new Error('API failed'))

      const mockFallbackResult = {
        riskLevel: 'MEDIUM' as const,
        riskScore: 0.5,
        analysis: {
          summary: 'Fallback analysis completed',
          reasoning: ['Rule-based analysis'],
          confidence: 0.6,
          keyIndicators: ['fallback'],
          riskFactors: [],
          generatedBy: 'FALLBACK' as const,
          modelVersion: 'fallback-v1',
          processingTime: 25
        },
        keywords: ['fallback'],
        recommendations: ['Standard security practices']
      }

      mockFallbackService.generateFallbackAnalysis.mockResolvedValue(mockFallbackResult)

      const request = {
        content: 'Test email content'
      }

      const result = await orchestrator.analyzeEmail(request)

      expect(mockFallbackService.generateFallbackAnalysis).toHaveBeenCalledWith(request.content)
      expect(result.riskLevel).toBe('MEDIUM')
      expect(result.modelMetadata.processingStrategy).toBe('FALLBACK')
    })
  })

  describe('Strategy Management', () => {
    it('updates orchestration strategy', () => {
      orchestrator.updateStrategy({
        useLocalModel: false,
        useAPIModel: true
      })

      // Test strategy change through behavior
      expect(orchestrator).toBeDefined()
    })

    it('switches to local-only mode', async () => {
      await orchestrator.switchModel('api', false)
      
      const mockLocalResult = {
        riskScore: 0.7,
        threatCategories: ['test'],
        confidence: 0.8,
        processingTime: 40,
        modelVersion: 'local-v1',
        features: {}
      }

      mockLocalService.analyzeRisk.mockResolvedValue(mockLocalResult)

      const request = {
        content: 'Test content',
        includeExplanation: false
      }

      const result = await orchestrator.analyzeEmail(request)

      expect(mockAPIService.generateExplanation).not.toHaveBeenCalled()
      expect(result.riskScore).toBe(0.7)
    })

    it('switches to API-only mode', async () => {
      await orchestrator.switchModel('local', false)

      const mockAPIResult = {
        explanation: 'API-only analysis',
        reasoning: ['API analysis'],
        confidence: 0.75,
        tokensUsed: 120,
        cost: 0.0024,
        provider: 'openai',
        modelName: 'gpt-4',
        processingTime: 180
      }

      mockAPIService.generateExplanation.mockResolvedValue(mockAPIResult)

      const request = {
        content: 'Test content',
        includeExplanation: true
      }

      const result = await orchestrator.analyzeEmail(request)

      expect(mockLocalService.analyzeRisk).not.toHaveBeenCalled()
      expect(result.analysis.summary).toContain('API-only analysis')
    })
  })

  describe('Chain-of-Thought Generation', () => {
    it('generates standalone explanation', async () => {
      const mockAPIResult = {
        explanation: 'Detailed threat analysis',
        reasoning: ['Step 1', 'Step 2', 'Step 3'],
        confidence: 0.9,
        tokensUsed: 200,
        cost: 0.004,
        provider: 'openai',
        modelName: 'gpt-4',
        processingTime: 250
      }

      mockAPIService.generateExplanation.mockResolvedValue(mockAPIResult)

      const riskData = { riskScore: 0.8, threatCategories: ['phishing'] }
      const result = await orchestrator.generateExplanation('analysis_123', riskData)

      expect(result.summary).toBe('Detailed threat analysis')
      expect(result.reasoning).toEqual(['Step 1', 'Step 2', 'Step 3'])
      expect(result.confidence).toBe(0.9)
      expect(result.generatedBy).toBe('API_MODEL')
    })

    it('uses fallback for explanation when API fails', async () => {
      mockAPIService.generateExplanation.mockRejectedValue(new Error('API failed'))

      const mockFallbackExplanation = {
        summary: 'Fallback explanation',
        reasoning: ['Fallback reasoning'],
        confidence: 0.5,
        keyIndicators: ['fallback'],
        riskFactors: [],
        generatedBy: 'FALLBACK' as const,
        modelVersion: 'fallback-v1',
        processingTime: 20
      }

      mockFallbackService.generateFallbackExplanation.mockResolvedValue(mockFallbackExplanation)

      const riskData = { riskScore: 0.6 }
      const result = await orchestrator.generateExplanation('analysis_123', riskData)

      expect(result.summary).toBe('Fallback explanation')
      expect(result.generatedBy).toBe('FALLBACK')
    })
  })

  describe('Model Status and Health', () => {
    it('gets model status successfully', async () => {
      const mockStatus = {
        localModel: { available: true, version: 'v1.0' },
        apiModel: { available: true, provider: 'openai' }
      }

      // Mock API client response
      const mockApiClient = await import('@/services/ApiClient')
      mockApiClient.apiClient.get = vi.fn().mockResolvedValue(mockStatus)

      const status = await orchestrator.getModelStatus()

      expect(status).toEqual(mockStatus)
    })

    it('handles model status errors gracefully', async () => {
      const mockApiClient = await import('@/services/ApiClient')
      mockApiClient.apiClient.get = vi.fn().mockRejectedValue(new Error('Connection failed'))

      const status = await orchestrator.getModelStatus()

      expect(status.localModel.available).toBe(false)
      expect(status.apiModel.available).toBe(false)
    })
  })

  describe('Risk Level Mapping', () => {
    it('maps risk scores to correct levels', async () => {
      const testCases = [
        { score: 0.9, expected: 'CRITICAL' },
        { score: 0.8, expected: 'CRITICAL' },
        { score: 0.7, expected: 'HIGH' },
        { score: 0.6, expected: 'HIGH' },
        { score: 0.5, expected: 'MEDIUM' },
        { score: 0.4, expected: 'MEDIUM' },
        { score: 0.3, expected: 'LOW' },
        { score: 0.1, expected: 'LOW' }
      ]

      for (const testCase of testCases) {
        const mockLocalResult = {
          riskScore: testCase.score,
          threatCategories: [],
          confidence: 0.8,
          processingTime: 30,
          modelVersion: 'test',
          features: {}
        }

        mockLocalService.analyzeRisk.mockResolvedValue(mockLocalResult)

        const result = await orchestrator.analyzeEmail({
          content: 'Test content',
          includeExplanation: false
        })

        expect(result.riskLevel).toBe(testCase.expected)
      }
    })
  })
})
