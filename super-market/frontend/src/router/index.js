import { createRouter, createWebHashHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue')
  },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/cashier',
    children: [
      {
        path: 'cashier',
        name: 'Cashier',
        component: () => import('../views/Cashier.vue'),
        meta: { title: '收银台', icon: 'ShoppingCart' }
      },
      {
        path: 'products',
        name: 'Products',
        component: () => import('../views/Products.vue'),
        meta: { title: '商品管理', icon: 'Goods', adminOnly: true }
      },
      {
        path: 'stock',
        name: 'Stock',
        component: () => import('../views/Stock.vue'),
        meta: { title: '进销存', icon: 'Box', adminOnly: true }
      },
      {
        path: 'transactions',
        name: 'Transactions',
        component: () => import('../views/Transactions.vue'),
        meta: { title: '交易记录', icon: 'List' }
      },
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/Dashboard.vue'),
        meta: { title: '经营概况', icon: 'DataAnalysis', adminOnly: true }
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('../views/Users.vue'),
        meta: { title: '用户管理', icon: 'User', adminOnly: true }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  if (to.path !== '/login' && !userStore.isLoggedIn) {
    next('/login')
  } else if (to.meta.adminOnly && !userStore.isAdmin) {
    const permissions = userStore.user?.permissions || []
    if (permissions.includes(to.path.replace('/', ''))) {
      next()
    } else {
      next('/cashier')
    }
  } else {
    next()
  }
})

export default router
