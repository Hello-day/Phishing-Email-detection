/**
 * Security-related TypeScript type definitions
 */

export interface ThreatEntry {
  id: number
  domain: string
  ip_address?: string
  threat_level: ThreatLevel
  attack_count: number
  first_detected: string
  last_updated: string
  ai_analysis_summary?: string
  cross_validation: Record<string, any>
  added_by: string
}

export interface WhitelistEntry {
  id: number
  domain: string
  ip_address?: string
  added_by: string
  added_date: string
  reason: string
  approved_by?: string
  approval_date?: string
}

export interface EmailAnalysisRequest {
  email_content: string
  include_explanation: boolean
  explanation_type: 'detailed' | 'concise' | 'structured'
  store_result: boolean
}

export interface EmailAnalysisResponse {
  analysis_id?: number
  is_phishing: boolean
  confidence: number
  threat_level: string
  risk_level: string
  processing_time: number
  keywords: string[]
  recommendations: string[]
  explanation?: string
  explanation_type?: string
  model_versions: Record<string, string>
  quality_score?: number
  strategy_used: string
  timestamp: string
}

export interface ChainOfThoughtAnalysis {
  summary: string
  reasoning: string[]
  confidence: number
  key_indicators: string[]
  risk_factors: RiskFactor[]
  generated_by: 'LOCAL_MODEL' | 'API_MODEL' | 'HYBRID'
  model_version: string
  processing_time: number
}

export interface RiskFactor {
  type: string
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'
  description: string
  confidence: number
}

export interface SecurityStats {
  blacklist_count: number
  whitelist_count: number
  recent_attacks: AttackTrend[]
  threat_levels: ThreatLevelStats
  system_status: string
}

export interface AttackTrend {
  date: string
  count: number
  threat_type: string
}

export interface ThreatLevelStats {
  critical: number
  high: number
  medium: number
  low: number
}

export interface BlacklistAddRequest {
  domain: string
  ip_address?: string
  threat_level: ThreatLevel
  reason: string
  ai_analysis_summary?: string
}

export enum ThreatLevel {
  LOW = 'low',
  MEDIUM = 'medium', 
  HIGH = 'high',
  CRITICAL = 'critical'
}

export enum AppealType {
  POST_ACTION = 'post_action',
  REVIEW_REQUEST = 'review_request'
}

export enum AppealStatus {
  PENDING = 'pending',
  APPROVED = 'approved',
  REJECTED = 'rejected'
} 