/**
 * Fallback Service
 * Provides fallback analysis when AI models are unavailable
 */

import type { 
  ChainOfThoughtAnalysis,
  EmailAnalysisResult 
} from '@/types/ai/analysis'

export interface FallbackAnalysisResult {
  riskLevel: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'
  riskScore: number
  analysis: ChainOfThoughtAnalysis
  keywords: string[]
  recommendations: string[]
}

export class FallbackService {
  private suspiciousPatterns: RegExp[]
  private urgencyPatterns: RegExp[]
  private financialPatterns: RegExp[]
  private actionPatterns: RegExp[]
  private threatPatterns: RegExp[]

  constructor() {
    this.initializePatterns()
  }

  /**
   * Generate fallback analysis using rule-based detection
   */
  async generateFallbackAnalysis(content: string): Promise<FallbackAnalysisResult> {
    const analysis = this.analyzeWithRules(content)
    
    const cotAnalysis: ChainOfThoughtAnalysis = {
      summary: this.generateSummary(analysis),
      reasoning: this.generateReasoning(analysis),
      confidence: analysis.confidence,
      keyIndicators: analysis.indicators,
      riskFactors: analysis.riskFactors,
      generatedBy: 'FALLBACK',
      modelVersion: 'rule-based-v1',
      processingTime: 50 // Simulated processing time
    }

    return {
      riskLevel: analysis.riskLevel,
      riskScore: analysis.riskScore,
      analysis: cotAnalysis,
      keywords: analysis.keywords,
      recommendations: this.generateRecommendations(analysis.riskLevel)
    }
  }

  /**
   * Generate fallback Chain-of-Thought explanation
   */
  async generateFallbackExplanation(riskData: any): Promise<ChainOfThoughtAnalysis> {
    const riskScore = riskData?.riskScore || 0.5
    const riskLevel = this.mapRiskScoreToLevel(riskScore)
    
    return {
      summary: `Rule-based analysis indicates ${riskLevel.toLowerCase()} risk level based on pattern matching.`,
      reasoning: [
        'Analysis performed using rule-based detection patterns',
        'Content evaluated against known phishing indicators',
        'Risk assessment based on suspicious pattern frequency',
        'Confidence adjusted for fallback analysis limitations'
      ],
      confidence: Math.max(0.3, riskScore * 0.7), // Lower confidence for fallback
      keyIndicators: ['rule-based-analysis'],
      riskFactors: [],
      generatedBy: 'FALLBACK',
      modelVersion: 'rule-based-v1',
      processingTime: 25
    }
  }

  /**
   * Check if fallback service is available
   */
  isAvailable(): boolean {
    return true // Fallback is always available
  }

  /**
   * Get fallback service capabilities
   */
  getCapabilities(): string[] {
    return [
      'rule-based-detection',
      'pattern-matching',
      'basic-risk-assessment',
      'keyword-extraction',
      'recommendation-generation'
    ]
  }

  /**
   * Private analysis methods
   */
  private analyzeWithRules(content: string): any {
    const normalizedContent = content.toLowerCase()
    const indicators: string[] = []
    const keywords: string[] = []
    const riskFactors: any[] = []
    let riskScore = 0.1 // Base risk score

    // Check for suspicious patterns
    const suspiciousMatches = this.checkPatterns(normalizedContent, this.suspiciousPatterns)
    if (suspiciousMatches.length > 0) {
      riskScore += 0.3
      indicators.push('suspicious-language')
      keywords.push(...suspiciousMatches)
      riskFactors.push({
        type: 'suspicious_language',
        severity: 'medium',
        matches: suspiciousMatches
      })
    }

    // Check for urgency indicators
    const urgencyMatches = this.checkPatterns(normalizedContent, this.urgencyPatterns)
    if (urgencyMatches.length > 0) {
      riskScore += 0.2
      indicators.push('urgency-pressure')
      keywords.push(...urgencyMatches)
      riskFactors.push({
        type: 'urgency_pressure',
        severity: 'medium',
        matches: urgencyMatches
      })
    }

    // Check for financial content
    const financialMatches = this.checkPatterns(normalizedContent, this.financialPatterns)
    if (financialMatches.length > 0) {
      riskScore += 0.25
      indicators.push('financial-content')
      keywords.push(...financialMatches)
      riskFactors.push({
        type: 'financial_content',
        severity: 'high',
        matches: financialMatches
      })
    }

    // Check for action requests
    const actionMatches = this.checkPatterns(normalizedContent, this.actionPatterns)
    if (actionMatches.length > 0) {
      riskScore += 0.15
      indicators.push('action-requests')
      keywords.push(...actionMatches)
      riskFactors.push({
        type: 'action_requests',
        severity: 'medium',
        matches: actionMatches
      })
    }

    // Check for threat language
    const threatMatches = this.checkPatterns(normalizedContent, this.threatPatterns)
    if (threatMatches.length > 0) {
      riskScore += 0.35
      indicators.push('threat-language')
      keywords.push(...threatMatches)
      riskFactors.push({
        type: 'threat_language',
        severity: 'high',
        matches: threatMatches
      })
    }

    // Check for URLs and links
    const urlMatches = content.match(/https?:\/\/[^\s]+/gi) || []
    if (urlMatches.length > 0) {
      const suspiciousUrls = urlMatches.filter(url => 
        this.isSuspiciousUrl(url)
      )
      
      if (suspiciousUrls.length > 0) {
        riskScore += 0.4
        indicators.push('suspicious-urls')
        keywords.push('suspicious-links')
        riskFactors.push({
          type: 'suspicious_urls',
          severity: 'high',
          matches: suspiciousUrls
        })
      }
    }

    // Normalize risk score
    riskScore = Math.min(1.0, riskScore)
    
    // Calculate confidence based on number of indicators
    const confidence = Math.min(0.8, 0.3 + (indicators.length * 0.1))

    return {
      riskScore,
      riskLevel: this.mapRiskScoreToLevel(riskScore),
      confidence,
      indicators,
      keywords: [...new Set(keywords)], // Remove duplicates
      riskFactors
    }
  }

  private checkPatterns(content: string, patterns: RegExp[]): string[] {
    const matches: string[] = []
    
    patterns.forEach(pattern => {
      const found = content.match(pattern)
      if (found) {
        matches.push(...found)
      }
    })
    
    return [...new Set(matches)] // Remove duplicates
  }

  private isSuspiciousUrl(url: string): boolean {
    const suspiciousDomains = [
      '.tk', '.ml', '.ga', '.cf', // Free domains
      'bit.ly', 'tinyurl.com', 'short.link' // URL shorteners
    ]
    
    const suspiciousPatterns = [
      /[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}/, // IP addresses
      /[a-z0-9]{20,}\.com/, // Long random domains
      /secure.*[0-9]+\./, // Fake secure domains
    ]
    
    return suspiciousDomains.some(domain => url.includes(domain)) ||
           suspiciousPatterns.some(pattern => pattern.test(url))
  }

  private generateSummary(analysis: any): string {
    const { riskLevel, indicators, riskScore } = analysis
    
    if (riskLevel === 'CRITICAL') {
      return `Critical security threat detected with ${(riskScore * 100).toFixed(0)}% risk score. Multiple suspicious indicators found including ${indicators.slice(0, 2).join(' and ')}.`
    } else if (riskLevel === 'HIGH') {
      return `High risk email detected with suspicious patterns including ${indicators.slice(0, 2).join(' and ')}. Exercise extreme caution.`
    } else if (riskLevel === 'MEDIUM') {
      return `Medium risk email with some concerning elements. Review carefully before taking any action.`
    } else {
      return `Low risk email with minimal suspicious indicators. Standard security practices apply.`
    }
  }

  private generateReasoning(analysis: any): string[] {
    const reasoning: string[] = [
      'Email content analyzed using rule-based pattern matching',
      `Risk score calculated as ${(analysis.riskScore * 100).toFixed(0)}% based on detected patterns`
    ]

    if (analysis.indicators.includes('suspicious-language')) {
      reasoning.push('Suspicious language patterns detected that match known phishing techniques')
    }
    
    if (analysis.indicators.includes('urgency-pressure')) {
      reasoning.push('Urgency indicators found that create pressure for immediate action')
    }
    
    if (analysis.indicators.includes('financial-content')) {
      reasoning.push('Financial content detected which is commonly used in fraud attempts')
    }
    
    if (analysis.indicators.includes('threat-language')) {
      reasoning.push('Threatening language identified that attempts to coerce user action')
    }
    
    if (analysis.indicators.includes('suspicious-urls')) {
      reasoning.push('Suspicious URLs found that may lead to malicious websites')
    }

    reasoning.push(`Confidence level adjusted to ${(analysis.confidence * 100).toFixed(0)}% for rule-based analysis`)

    return reasoning
  }

  private generateRecommendations(riskLevel: string): string[] {
    switch (riskLevel) {
      case 'CRITICAL':
        return [
          'Do not interact with this email in any way',
          'Report to security team immediately',
          'Block sender and domain',
          'Delete email after reporting'
        ]
      case 'HIGH':
        return [
          'Exercise extreme caution',
          'Do not click any links or download attachments',
          'Verify sender through alternative communication channel',
          'Consider reporting to security team'
        ]
      case 'MEDIUM':
        return [
          'Review email content carefully',
          'Verify sender identity if unexpected',
          'Be cautious with links and attachments',
          'Apply standard security practices'
        ]
      case 'LOW':
      default:
        return [
          'Email appears relatively safe',
          'Apply standard security practices',
          'Remain vigilant for any unusual requests'
        ]
    }
  }

  private mapRiskScoreToLevel(score: number): 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL' {
    if (score >= 0.8) return 'CRITICAL'
    if (score >= 0.6) return 'HIGH'
    if (score >= 0.4) return 'MEDIUM'
    return 'LOW'
  }

  private initializePatterns(): void {
    this.suspiciousPatterns = [
      /verify.*account/gi,
      /suspend.*account/gi,
      /click.*here/gi,
      /act.*now/gi,
      /limited.*time/gi,
      /congratulations.*winner/gi
    ]

    this.urgencyPatterns = [
      /urgent/gi,
      /immediate/gi,
      /asap/gi,
      /quickly/gi,
      /expires?.*today/gi,
      /within.*hours?/gi
    ]

    this.financialPatterns = [
      /bank.*account/gi,
      /credit.*card/gi,
      /payment.*method/gi,
      /refund/gi,
      /transaction/gi,
      /billing/gi
    ]

    this.actionPatterns = [
      /click.*link/gi,
      /download.*attachment/gi,
      /update.*information/gi,
      /confirm.*identity/gi,
      /verify.*details/gi
    ]

    this.threatPatterns = [
      /account.*closed/gi,
      /legal.*action/gi,
      /security.*breach/gi,
      /unauthorized.*access/gi,
      /will.*be.*terminated/gi
    ]
  }
}
