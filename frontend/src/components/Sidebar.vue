<template>
  <aside class="app-sidebar">
    <div class="sidebar-logo">
      <h1>BioBalance</h1>
      <span>Centro de Control Total</span>
    </div>

    <nav class="sidebar-nav">
      <router-link to="/dashboard" custom v-slot="{ navigate, isActive }">
        <button class="nav-item" :class="{ active: isActive }" @click="navigate">
          <span class="nav-icon">🏠</span> Dashboard
        </button>
      </router-link>
      <router-link to="/diet" custom v-slot="{ navigate, isActive }">
        <button class="nav-item" :class="{ active: isActive }" @click="navigate">
          <span class="nav-icon">🥗</span> Plan de Dieta
        </button>
      </router-link>
      <router-link to="/scanner" custom v-slot="{ navigate, isActive }">
        <button class="nav-item" :class="{ active: isActive }" @click="navigate">
          <span class="nav-icon">📷</span> Escáner IA
        </button>
      </router-link>
      <router-link to="/hydration" custom v-slot="{ navigate, isActive }">
        <button class="nav-item" :class="{ active: isActive }" @click="navigate">
          <span class="nav-icon">💧</span> Hidratación
        </button>
      </router-link>
      <router-link to="/workouts" custom v-slot="{ navigate, isActive }">
        <button class="nav-item" :class="{ active: isActive }" @click="navigate">
          <span class="nav-icon">🏋️</span> Entrenamientos
        </button>
      </router-link>
      <router-link to="/progress" custom v-slot="{ navigate, isActive }">
        <button class="nav-item" :class="{ active: isActive }" @click="navigate">
          <span class="nav-icon">📈</span> Progreso
        </button>
      </router-link>
    </nav>

    <div class="sidebar-footer">
      <button class="nav-item" @click="logout" style="color: #ef4444">
        <span class="nav-icon">🚪</span> Cerrar Sesión
      </button>
    </div>
  </aside>
</template>

<script setup>
import { useAuthStore } from '../stores/auth';
import { useRouter } from 'vue-router';

const authStore = useAuthStore();
const router = useRouter();

const logout = () => {
  authStore.logout();
  router.push('/login');
};
</script>
