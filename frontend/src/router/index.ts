/**
 * Vue Router Configuration for Intelligent Security Center
 * Defines all routes, navigation guards, and access controls
 */

import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

// Route guards
const requireAuth = (to: any, from: any, next: any) => {
  const authStore = useAuthStore()
  if (authStore.isAuthenticated) {
    next()
  } else {
    next('/login')
  }
}

const requireRole = (roles: string[]) => (to: any, from: any, next: any) => {
  const authStore = useAuthStore()
  if (!authStore.isAuthenticated) {
    next('/login')
    return
  }

  const userRole = authStore.user?.role
  if (roles.includes(userRole)) {
    next()
  } else {
    next('/unauthorized')
  }
}

const redirectIfAuthenticated = (to: any, from: any, next: any) => {
  const authStore = useAuthStore()
  if (authStore.isAuthenticated) {
    next('/dashboard')
  } else {
    next()
  }
}

const routes = [
  // Redirect root to dashboard
  {
    path: '/',
    redirect: '/dashboard'
  },

  // Authentication routes
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginView.vue'),
    beforeEnter: redirectIfAuthenticated,
    meta: {
      title: 'Login - Security Center',
      layout: 'auth'
    }
  },

  // Main application routes (protected)
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/SecurityDashboard.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'Dashboard - Security Center',
      requiresAuth: true
    }
  },

  // Fallback route for development
  // Email Analysis
  {
    path: '/analysis',
    name: 'EmailAnalysis',
    component: () => import('@/views/EmailAnalysisView.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'Email Analysis - Security Center',
      requiresAuth: true
    }
  },

  // User Appeals (handled by AppealForm component)
  {
    path: '/appeals',
    name: 'UserAppeals',
    component: () => import('@/components/security/AppealForm.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'My Appeals - Security Center',
      requiresAuth: true
    }
  },

  // Security Management (Security Analyst and Admin)
  {
    path: '/blacklist',
    name: 'BlacklistManagement',
    component: () => import('@/views/BlacklistManagementView.vue'),
    beforeEnter: requireRole(['security_analyst', 'admin', 'super_admin']),
    meta: {
      title: 'Blacklist Management - Security Center',
      requiresAuth: true,
      requiresRole: ['security_analyst', 'admin', 'super_admin']
    }
  },
  {
    path: '/whitelist',
    name: 'WhitelistManagement',
    component: () => import('@/views/WhitelistManagementView.vue'),
    beforeEnter: requireRole(['security_analyst', 'admin', 'super_admin']),
    meta: {
      title: 'Whitelist Management - Security Center',
      requiresAuth: true,
      requiresRole: ['security_analyst', 'admin', 'super_admin']
    }
  },

  // Admin routes
  {
    path: '/admin',
    name: 'AdminDashboard',
    component: () => import('@/views/admin/AdminDashboard.vue'),
    beforeEnter: requireRole(['admin', 'super_admin']),
    meta: {
      title: 'Admin Dashboard - Security Center',
      requiresAuth: true,
      requiresRole: ['admin', 'super_admin']
    }
  },
  {
    path: '/admin/users',
    name: 'AdminUserManagement',
    component: () => import('@/views/admin/UserManagementView.vue'),
    beforeEnter: requireRole(['admin', 'super_admin']),
    meta: {
      title: 'User Management - Security Center',
      requiresAuth: true,
      requiresRole: ['admin', 'super_admin']
    }
  },
  {
    path: '/admin/appeals',
    name: 'AdminAppealManagement',
    component: () => import('@/views/admin/AppealManagementView.vue'),
    beforeEnter: requireRole(['admin', 'super_admin']),
    meta: {
      title: 'Appeal Management - Security Center',
      requiresAuth: true,
      requiresRole: ['admin', 'super_admin']
    }
  },


  // Error pages
  {
    path: '/unauthorized',
    name: 'Unauthorized',
    component: () => import('@/views/errors/UnauthorizedView.vue'),
    meta: {
      title: 'Unauthorized - Security Center'
    }
  },

  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/SecurityDashboard.vue'), // Temporarily redirect to dashboard
    meta: {
      title: 'Page Not Found - Security Center'
    }
  }

  // === TEMPORARILY COMMENTED OUT ROUTES ===
  // The following routes are commented out because the Vue components don't exist yet
  // Uncomment and create the corresponding .vue files when implementing these features
  
  /*
  {
    path: '/register',
    name: 'Register', 
    component: () => import('@/views/RegisterView.vue'),
    beforeEnter: redirectIfAuthenticated,
    meta: {
      title: 'Register - Security Center',
      layout: 'auth'
    }
  },
  {
    path: '/forgot-password',
    name: 'ForgotPassword',
    component: () => import('@/views/ForgotPasswordView.vue'),
    beforeEnter: redirectIfAuthenticated,
    meta: {
      title: 'Reset Password - Security Center',
      layout: 'auth'
    }
  },
  {
    path: '/analysis',
    name: 'EmailAnalysis',
    component: () => import('@/views/EmailAnalysisView.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'Email Analysis - Security Center',
      requiresAuth: true
    }
  },
  {
    path: '/blacklist',
    name: 'BlacklistManagement',
    component: () => import('@/views/BlacklistManagementView.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'Blacklist Management - Security Center',
      requiresAuth: true,
      requiresRole: ['security_analyst', 'admin']
    }
  },
  {
    path: '/whitelist',
    name: 'WhitelistManagement',
    component: () => import('@/views/WhitelistManagementView.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'Whitelist Management - Security Center',
      requiresAuth: true,
      requiresRole: ['security_analyst', 'admin']
    }
  },
  {
    path: '/appeals',
    name: 'UserAppeals',
    component: () => import('@/views/UserAppealsView.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'My Appeals - Security Center',
      requiresAuth: true
    }
  },
  {
    path: '/profile',
    name: 'UserProfile',
    component: () => import('@/views/UserProfileView.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'Profile - Security Center',
      requiresAuth: true
    }
  },
  {
    path: '/settings',
    name: 'UserSettings',
    component: () => import('@/views/UserSettingsView.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'Settings - Security Center',
      requiresAuth: true
    }
  },
  // Admin routes
  {
    path: '/admin',
    name: 'AdminDashboard',
    component: () => import('@/views/admin/AdminDashboard.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'Admin Dashboard - Security Center',
      requiresAuth: true,
      requiresRole: ['admin']
    }
  },
  {
    path: '/admin/appeals',
    name: 'AdminAppealManagement',
    component: () => import('@/views/admin/AppealManagementView.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'Appeal Management - Security Center',
      requiresAuth: true,
      requiresRole: ['admin']
    }
  },
  {
    path: '/admin/audit',
    name: 'AdminAuditLogs',
    component: () => import('@/views/admin/AuditLogsView.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'Audit Logs - Security Center',
      requiresAuth: true,
      requiresRole: ['admin']
    }
  },
  {
    path: '/admin/models',
    name: 'AdminModelManagement',
    component: () => import('@/views/admin/ModelManagementView.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'Model Management - Security Center',
      requiresAuth: true,
      requiresRole: ['admin']
    }
  },
  {
    path: '/admin/users',
    name: 'AdminUserManagement',
    component: () => import('@/views/admin/UserManagementView.vue'),
    beforeEnter: requireAuth,
    meta: {
      title: 'User Management - Security Center',
      requiresAuth: true,
      requiresRole: ['admin']
    }
  },
  {
    path: '/help',
    name: 'HelpSupport',
    component: () => import('@/views/HelpSupportView.vue'),
    meta: {
      title: 'Help & Support - Security Center'
    }
  },
  {
    path: '/unauthorized',
    name: 'Unauthorized',
    component: () => import('@/views/errors/UnauthorizedView.vue'),
    meta: {
      title: 'Unauthorized - Security Center'
    }
  }
  */
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0 }
    }
  }
})

// Global navigation guard
router.beforeEach((to, from, next) => {
  // Set page title
  document.title = to.meta?.title as string || 'Intelligent Security Policy Center'
  next()
})

export default router 