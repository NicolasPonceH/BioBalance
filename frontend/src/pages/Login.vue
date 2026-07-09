<template>
  <div class="auth-wrapper">
    <div class="glass-panel">
      <div class="auth-header">
        <h1 class="auth-title">BioBalance</h1>
        <p class="auth-subtitle">Accede a tu panel hiperpersonalizado</p>
      </div>

      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label class="form-label">Correo Electrónico</label>
          <input type="email" v-model="email" class="form-input" required placeholder="tu@email.com" />
        </div>
        
        <div class="form-group">
          <label class="form-label">Contraseña</label>
          <input type="password" v-model="password" class="form-input" required placeholder="••••••••" />
        </div>

        <div v-if="error" class="error-msg">
          {{ error }}
        </div>

        <button type="submit" class="btn-primary" :disabled="loading">
          {{ loading ? 'Ingresando...' : 'Iniciar Sesión' }}
        </button>

        <div class="register-prompt">
          ¿No tienes una cuenta? <router-link to="/register" class="auth-link">Regístrate</router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useAuthStore } from '../stores/auth';
import { useRouter } from 'vue-router';

const email = ref('');
const password = ref('');
const error = ref('');
const loading = ref(false);

const authStore = useAuthStore();
const router = useRouter();

const handleLogin = async () => {
  loading.value = true;
  error.value = '';
  try {
    await authStore.login(email.value, password.value);
    router.push('/dashboard');
  } catch (err) {
    error.value = "Credenciales incorrectas o problema de red.";
  } finally {
    loading.value = false;
  }
};
</script>

<style scoped>
.error-msg {
  color: var(--error);
  font-size: 0.875rem;
  margin-bottom: 1rem;
  text-align: center;
}
.register-prompt {
  margin-top: 1.5rem;
  text-align: center;
  font-size: 0.9rem;
  color: var(--text-secondary);
}
</style>
