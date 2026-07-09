import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '../stores/auth';

import Login from '../pages/Login.vue';
import Register from '../pages/Register.vue';

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: Login, name: 'Login' },
  { path: '/register', component: Register, name: 'Register' },
  { 
    path: '/dashboard', 
    name: 'Dashboard',
    component: () => import('../pages/Dashboard.vue'),
    meta: { requiresAuth: true }
  },
  { 
    path: '/scanner', 
    name: 'Scanner',
    component: () => import('../pages/Scanner.vue'),
    meta: { requiresAuth: true }
  },
  { 
    path: '/diet', name: 'DietPlan',
    component: () => import('../pages/DietPlan.vue'),
    meta: { requiresAuth: true }
  },
  { 
    path: '/hydration', name: 'Hydration',
    component: () => import('../pages/Hydration.vue'),
    meta: { requiresAuth: true }
  },
  { 
    path: '/workouts', name: 'Workouts',
    component: () => import('../pages/Workouts.vue'),
    meta: { requiresAuth: true }
  },
  { 
    path: '/progress', name: 'Progress',
    component: () => import('../pages/Progress.vue'),
    meta: { requiresAuth: true }
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

router.beforeEach((to, from) => {
  const authStore = useAuthStore();
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return '/login';
  }
});

export default router;
