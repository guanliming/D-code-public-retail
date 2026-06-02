import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'Customer', component: () => import('../views/Customer.vue') },
  { path: '/kitchen', name: 'Kitchen', component: () => import('../views/Kitchen.vue') },
  { path: '/admin', name: 'Admin', component: () => import('../views/Admin.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
