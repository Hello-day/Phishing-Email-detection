/**
 * Accessibility Composable
 * Provides accessibility utilities and WCAG 2.1 AA compliance helpers
 */

import { ref, onMounted, onUnmounted, nextTick } from 'vue'

export interface AccessibilityOptions {
  announceChanges?: boolean
  focusManagement?: boolean
  keyboardNavigation?: boolean
  highContrast?: boolean
}

export function useAccessibility(options: AccessibilityOptions = {}) {
  const {
    announceChanges = true,
    focusManagement = true,
    keyboardNavigation = true,
    highContrast = false
  } = options

  // Screen reader announcements
  const announcer = ref<HTMLElement | null>(null)
  const isHighContrast = ref(highContrast)
  const reducedMotion = ref(false)

  /**
   * Announce message to screen readers
   */
  const announce = (message: string, priority: 'polite' | 'assertive' = 'polite') => {
    if (!announceChanges || !announcer.value) return

    announcer.value.setAttribute('aria-live', priority)
    announcer.value.textContent = message

    // Clear after announcement
    setTimeout(() => {
      if (announcer.value) {
        announcer.value.textContent = ''
      }
    }, 1000)
  }

  /**
   * Focus management utilities
   */
  const focusElement = (selector: string | HTMLElement) => {
    if (!focusManagement) return

    nextTick(() => {
      const element = typeof selector === 'string' 
        ? document.querySelector(selector) as HTMLElement
        : selector

      if (element && element.focus) {
        element.focus()
      }
    })
  }

  const trapFocus = (container: HTMLElement) => {
    if (!focusManagement) return () => {}

    const focusableElements = container.querySelectorAll(
      'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
    ) as NodeListOf<HTMLElement>

    const firstElement = focusableElements[0]
    const lastElement = focusableElements[focusableElements.length - 1]

    const handleTabKey = (e: KeyboardEvent) => {
      if (e.key !== 'Tab') return

      if (e.shiftKey) {
        if (document.activeElement === firstElement) {
          lastElement.focus()
          e.preventDefault()
        }
      } else {
        if (document.activeElement === lastElement) {
          firstElement.focus()
          e.preventDefault()
        }
      }
    }

    container.addEventListener('keydown', handleTabKey)

    // Focus first element
    firstElement?.focus()

    // Return cleanup function
    return () => {
      container.removeEventListener('keydown', handleTabKey)
    }
  }

  /**
   * Keyboard navigation helpers
   */
  const handleArrowNavigation = (
    e: KeyboardEvent,
    items: HTMLElement[],
    currentIndex: number,
    onSelect?: (index: number) => void
  ) => {
    if (!keyboardNavigation) return currentIndex

    let newIndex = currentIndex

    switch (e.key) {
      case 'ArrowDown':
      case 'ArrowRight':
        newIndex = (currentIndex + 1) % items.length
        e.preventDefault()
        break
      case 'ArrowUp':
      case 'ArrowLeft':
        newIndex = currentIndex === 0 ? items.length - 1 : currentIndex - 1
        e.preventDefault()
        break
      case 'Home':
        newIndex = 0
        e.preventDefault()
        break
      case 'End':
        newIndex = items.length - 1
        e.preventDefault()
        break
      case 'Enter':
      case ' ':
        if (onSelect) {
          onSelect(currentIndex)
          e.preventDefault()
        }
        break
    }

    if (newIndex !== currentIndex) {
      items[newIndex]?.focus()
    }

    return newIndex
  }

  /**
   * Color contrast utilities
   */
  const toggleHighContrast = () => {
    isHighContrast.value = !isHighContrast.value
    document.documentElement.classList.toggle('high-contrast', isHighContrast.value)
    
    announce(
      isHighContrast.value 
        ? 'High contrast mode enabled' 
        : 'High contrast mode disabled'
    )
  }

  /**
   * Motion preferences
   */
  const checkMotionPreferences = () => {
    const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)')
    reducedMotion.value = mediaQuery.matches

    mediaQuery.addEventListener('change', (e) => {
      reducedMotion.value = e.matches
    })
  }

  /**
   * Skip link functionality
   */
  const createSkipLink = (targetId: string, text: string = 'Skip to main content') => {
    const skipLink = document.createElement('a')
    skipLink.href = `#${targetId}`
    skipLink.textContent = text
    skipLink.className = 'skip-link'
    skipLink.style.cssText = `
      position: absolute;
      top: -40px;
      left: 6px;
      background: #000;
      color: #fff;
      padding: 8px;
      text-decoration: none;
      z-index: 9999;
      border-radius: 4px;
    `

    skipLink.addEventListener('focus', () => {
      skipLink.style.top = '6px'
    })

    skipLink.addEventListener('blur', () => {
      skipLink.style.top = '-40px'
    })

    document.body.insertBefore(skipLink, document.body.firstChild)

    return skipLink
  }

  /**
   * ARIA live region for dynamic content
   */
  const createLiveRegion = () => {
    const liveRegion = document.createElement('div')
    liveRegion.setAttribute('aria-live', 'polite')
    liveRegion.setAttribute('aria-atomic', 'true')
    liveRegion.style.cssText = `
      position: absolute;
      left: -10000px;
      width: 1px;
      height: 1px;
      overflow: hidden;
    `
    document.body.appendChild(liveRegion)
    announcer.value = liveRegion

    return liveRegion
  }

  /**
   * Form validation announcements
   */
  const announceValidationError = (fieldName: string, error: string) => {
    announce(`${fieldName}: ${error}`, 'assertive')
  }

  const announceValidationSuccess = (message: string = 'Form submitted successfully') => {
    announce(message, 'polite')
  }

  /**
   * Loading state announcements
   */
  const announceLoading = (message: string = 'Loading...') => {
    announce(message, 'polite')
  }

  const announceLoadingComplete = (message: string = 'Content loaded') => {
    announce(message, 'polite')
  }

  // Setup and cleanup
  onMounted(() => {
    if (announceChanges) {
      createLiveRegion()
    }
    
    checkMotionPreferences()
    
    if (isHighContrast.value) {
      document.documentElement.classList.add('high-contrast')
    }
  })

  onUnmounted(() => {
    if (announcer.value) {
      document.body.removeChild(announcer.value)
    }
  })

  return {
    // State
    isHighContrast,
    reducedMotion,

    // Announcement functions
    announce,
    announceValidationError,
    announceValidationSuccess,
    announceLoading,
    announceLoadingComplete,

    // Focus management
    focusElement,
    trapFocus,

    // Keyboard navigation
    handleArrowNavigation,

    // Accessibility features
    toggleHighContrast,
    createSkipLink,

    // Utilities
    checkMotionPreferences
  }
}

// Global accessibility utilities
export const globalA11y = {
  /**
   * Check if element is visible to screen readers
   */
  isVisibleToScreenReader: (element: HTMLElement): boolean => {
    const style = window.getComputedStyle(element)
    return !(
      style.display === 'none' ||
      style.visibility === 'hidden' ||
      style.opacity === '0' ||
      element.hasAttribute('aria-hidden')
    )
  },

  /**
   * Generate unique ID for accessibility
   */
  generateId: (prefix: string = 'a11y'): string => {
    return `${prefix}-${Math.random().toString(36).substr(2, 9)}`
  },

  /**
   * Check color contrast ratio
   */
  checkContrast: (foreground: string, background: string): number => {
    // Simplified contrast calculation
    // In a real implementation, you'd use a proper color contrast library
    const getLuminance = (color: string): number => {
      // This is a simplified version - use a proper color library in production
      const rgb = color.match(/\d+/g)
      if (!rgb) return 0
      
      const [r, g, b] = rgb.map(x => {
        const val = parseInt(x) / 255
        return val <= 0.03928 ? val / 12.92 : Math.pow((val + 0.055) / 1.055, 2.4)
      })
      
      return 0.2126 * r + 0.7152 * g + 0.0722 * b
    }

    const l1 = getLuminance(foreground)
    const l2 = getLuminance(background)
    const lighter = Math.max(l1, l2)
    const darker = Math.min(l1, l2)
    
    return (lighter + 0.05) / (darker + 0.05)
  }
}
