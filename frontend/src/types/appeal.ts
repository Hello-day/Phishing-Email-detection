/**
 * Appeal system TypeScript type definitions
 */

import type { ThreatEntry } from './security'

export interface Appeal {
  id: number
  user_id: number
  domain: string
  appeal_type: AppealType
  reason: string
  status: AppealStatus
  submitted_at: string
  processed_at?: string
  processed_by?: string
  admin_decision?: string
  admin_reason?: string
  original_threat_data?: ThreatEntry
}

export interface AppealRequest {
  domain: string
  appeal_type: AppealType
  reason: string
}

export interface AppealResponse {
  id: number
  domain: string
  appeal_type: string
  reason: string
  status: string
  submitted_at: string
  processed_at?: string
  processed_by?: string
  admin_decision?: string
  admin_reason?: string
}

export interface AppealDecisionContext {
  appeal: Appeal
  original_analysis: ChainOfThoughtAnalysis
  historical_data: ThreatEntry[]
  user_history: Appeal[]
  risk_assessment: RiskAssessment
}

export interface AppealProcessRequest {
  decision: AppealDecision
  admin_reason: string
}

export interface RiskAssessment {
  overall_risk: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'
  confidence: number
  factors: string[]
  recommendation: string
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

export enum AppealType {
  POST_ACTION = 'post_action',
  REVIEW_REQUEST = 'review_request'
}

export enum AppealStatus {
  PENDING = 'pending',
  APPROVED = 'approved', 
  REJECTED = 'rejected'
}

export enum AppealDecision {
  APPROVE = 'approve',
  REJECT = 'reject'
} 