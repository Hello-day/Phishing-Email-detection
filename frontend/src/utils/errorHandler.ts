/**
 * Global Error Handler Utility
 * Centralized error handling for consistent user experience
 */

export interface ErrorDetails {
  message: string
  code?: string
  type: 'network' | 'validation' | 'authentication' | 'authorization' | 'server' | 'unknown'
  timestamp: Date
  context?: Record<string, any>
}

export class ErrorHandler {
  private static instance: ErrorHandler
  private errorLog: ErrorDetails[] = []

  private constructor() {}

  static getInstance(): ErrorHandler {
    if (!ErrorHandler.instance) {
      ErrorHandler.instance = new ErrorHandler()
    }
    return ErrorHandler.instance
  }

  /**
   * Handle and categorize errors
   */
  handleError(error: any, context?: Record<string, any>): ErrorDetails {
    const errorDetails: ErrorDetails = {
      message: this.extractErrorMessage(error),
      code: error.code || error.status?.toString(),
      type: this.categorizeError(error),
      timestamp: new Date(),
      context
    }

    // Log error for debugging
    this.logError(errorDetails)

    // Show user-friendly notification
    this.showUserNotification(errorDetails)

    return errorDetails
  }

  /**
   * Extract user-friendly error message
   */
  private extractErrorMessage(error: any): string {
    if (error.response?.data?.message) {
      return error.response.data.message
    }
    
    if (error.response?.data?.detail) {
      return Array.isArray(error.response.data.detail) 
        ? error.response.data.detail[0]?.msg || 'Validation error'
        : error.response.data.detail
    }

    if (error.message) {
      return error.message
    }

    return 'An unexpected error occurred'
  }

  /**
   * Categorize error type
   */
  private categorizeError(error: any): ErrorDetails['type'] {
    if (error.code === 'NETWORK_ERROR' || error.code === 'ECONNREFUSED') {
      return 'network'
    }

    if (error.response?.status === 401) {
      return 'authentication'
    }

    if (error.response?.status === 403) {
      return 'authorization'
    }

    if (error.response?.status === 422) {
      return 'validation'
    }

    if (error.response?.status >= 500) {
      return 'server'
    }

    return 'unknown'
  }

  /**
   * Log error for debugging
   */
  private logError(errorDetails: ErrorDetails): void {
    console.error('[ErrorHandler]', errorDetails)
    this.errorLog.push(errorDetails)

    // Keep only last 100 errors
    if (this.errorLog.length > 100) {
      this.errorLog = this.errorLog.slice(-100)
    }
  }

  /**
   * Show user-friendly notification
   */
  private showUserNotification(errorDetails: ErrorDetails): void {
    const userMessage = this.getUserFriendlyMessage(errorDetails)
    
    // You can integrate with your notification system here
    // For now, we'll use a simple console log
    console.warn('[User Notification]', userMessage)
  }

  /**
   * Get user-friendly error message
   */
  private getUserFriendlyMessage(errorDetails: ErrorDetails): string {
    switch (errorDetails.type) {
      case 'network':
        return 'Network connection error. Please check your internet connection and try again.'
      
      case 'authentication':
        return 'Authentication failed. Please log in again.'
      
      case 'authorization':
        return 'You do not have permission to perform this action.'
      
      case 'validation':
        return errorDetails.message || 'Please check your input and try again.'
      
      case 'server':
        return 'Server error occurred. Please try again later or contact support.'
      
      default:
        return errorDetails.message || 'An unexpected error occurred. Please try again.'
    }
  }

  /**
   * Get error log for debugging
   */
  getErrorLog(): ErrorDetails[] {
    return [...this.errorLog]
  }

  /**
   * Clear error log
   */
  clearErrorLog(): void {
    this.errorLog = []
  }

  /**
   * Check if error is retryable
   */
  isRetryable(errorDetails: ErrorDetails): boolean {
    return ['network', 'server'].includes(errorDetails.type)
  }
}

// Export singleton instance
export const errorHandler = ErrorHandler.getInstance()

// Utility functions for common use cases
export const handleApiError = (error: any, context?: Record<string, any>): ErrorDetails => {
  return errorHandler.handleError(error, context)
}

export const isNetworkError = (error: any): boolean => {
  return error.code === 'NETWORK_ERROR' || error.code === 'ECONNREFUSED'
}

export const isAuthenticationError = (error: any): boolean => {
  return error.response?.status === 401
}

export const isValidationError = (error: any): boolean => {
  return error.response?.status === 422
}
