import { createRouter, createWebHistory } from 'vue-router'
import ProductsView from '../views/ProductsView.vue'
import ShoppingListView from '../views/ShoppingListView.vue'
import LoginView from '../views/LoginView.vue'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    name: 'products',
    component: ProductsView,
    meta: { requiresAuth: true }
  },
  {
    path: '/shopping-list',
    name: 'shopping-list',
    component: ShoppingListView,
    meta: { requiresAuth: true }
  },
  {
    path: '/commerces',
    name: 'commerces',
    component: () => import('../views/CommercesView.vue'),
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Guard de navigation pour l'authentification
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  const requiresAuth = to.meta.requiresAuth !== false

  if (requiresAuth && !authStore.isAuthenticated) {
    // Rediriger vers login si non authentifié
    next({ name: 'login' })
  } else if (to.name === 'login' && authStore.isAuthenticated) {
    // Rediriger vers home si déjà authentifié
    next({ name: 'products' })
  } else {
    next()
  }
})

export default router