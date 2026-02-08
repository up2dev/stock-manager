import { createRouter, createWebHistory } from 'vue-router'
import ProductsView from '../views/ProductsView.vue'
import ShoppingListView from '../views/ShoppingListView.vue'

const routes = [
  {
    path: '/',
    name: 'products',
    component: ProductsView
  },
  {
    path: '/shopping-list',
    name: 'shopping-list',
    component: ShoppingListView
  },
  {
    path: '/commerces',
    name: 'commerces',
    component: () => import('../views/CommercesView.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
