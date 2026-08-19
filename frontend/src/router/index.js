import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../components/Register.vue'

const routes = [
    {
    path: '/',
    redirect: '/register'
  },
  {
    path: '/register',
    name: 'register',
    component: HomeView
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('../components/Login.vue')
  },
  {
    path: '/home',
    name: 'home',
    component: () => import('../components/HelloWorld.vue')
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router