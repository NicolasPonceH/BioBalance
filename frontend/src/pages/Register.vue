<template>
  <div class="wizard-wrapper">
    <div class="glass-panel">
      <div class="auth-header">
        <h1 class="auth-title">Crea tu Bioperfil</h1>
        <p class="auth-subtitle">Paso {{ step }} de 3: {{ stepTitles[step - 1] }}</p>
      </div>

      <!-- Step Progress -->
      <div class="progress-bar">
        <div class="progress-fill" :style="{ width: `${(step / 3) * 100}%` }"></div>
      </div>

      <form @submit.prevent="nextStep">
        <!-- Step 1: Cuenta y Datos Básicos -->
        <transition name="slide-fade" mode="out-in">
          <div v-if="step === 1" key="step1">
            <div class="form-row">
              <div class="form-group flex-1">
                <label class="form-label">Nombre</label>
                <input type="text" v-model="form.first_name" class="form-input" required />
              </div>
              <div class="form-group flex-1">
                <label class="form-label">Apellido</label>
                <input type="text" v-model="form.last_name" class="form-input" required />
              </div>
            </div>
            
            <div class="form-group">
              <label class="form-label">Email</label>
              <input type="email" v-model="form.email" class="form-input" required />
            </div>
            
            <div class="form-group">
              <label class="form-label">Contraseña</label>
              <input type="password" v-model="form.password" class="form-input" required minlength="8" />
            </div>

            <div class="form-row">
              <div class="form-group flex-1">
                <label class="form-label">Fecha de Nacimiento</label>
                <input type="date" v-model="form.profile.date_of_birth" class="form-input" required />
              </div>
              <div class="form-group flex-1">
                <label class="form-label">Género</label>
                <select v-model="form.profile.gender" class="form-input" required>
                  <option value="MALE">Masculino</option>
                  <option value="FEMALE">Femenino</option>
                  <option value="OTHER">Otro</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Step 2: Métricas Físicas -->
          <div v-else-if="step === 2" key="step2">
             <div class="form-row">
              <div class="form-group flex-1">
                <label class="form-label">Estatura (cm)</label>
                <input type="number" v-model="form.profile.height_cm" class="form-input" required min="50" max="250"/>
              </div>
              <div class="form-group flex-1">
                <label class="form-label">Peso (kg)</label>
                <input type="number" v-model="form.profile.weight_kg" class="form-input" required min="20" max="300" step="0.1"/>
              </div>
            </div>

            <div class="form-group">
              <label class="form-label">Objetivo Principal</label>
              <div class="goal-grid">
                <div class="goal-card" :class="{active: form.profile.physical_goal === 'WEIGHT_LOSS'}" @click="form.profile.physical_goal = 'WEIGHT_LOSS'">
                  📉 Perder Grasa
                </div>
                <div class="goal-card" :class="{active: form.profile.physical_goal === 'MAINTENANCE'}" @click="form.profile.physical_goal = 'MAINTENANCE'">
                  ⚖️ Mantener
                </div>
                <div class="goal-card" :class="{active: form.profile.physical_goal === 'MUSCLE_GAIN'}" @click="form.profile.physical_goal = 'MUSCLE_GAIN'">
                  💪 Ganar Músculo
                </div>
              </div>
            </div>
          </div>

          <!-- Step 3: Actividad y Patologías -->
          <div v-else-if="step === 3" key="step3">
            <div class="form-group">
              <label class="form-label">Niveles de Actividad</label>
              <select v-model="form.profile.activity_level" class="form-input" required>
                <option value="SEDENTARY">Sedentario (Oficina)</option>
                <option value="MODERATE">Moderado (1-3 días/sem)</option>
                <option value="ACTIVE">Activo (3-5 días/sem)</option>
                <option value="VERY_ACTIVE">Muy Activo (Atleta/6+ días)</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label">Condiciones Médicas (Opcional)</label>
              <div class="tags-input">
                <input type="text" v-model="currentCondition" @keydown.enter.prevent="addCondition" placeholder="Ej: Diabetes Tipo 2 (Presiona Enter)" class="form-input" />
                <div class="tags-container">
                  <span v-for="(cond, index) in form.profile.medical_conditions" :key="index" class="tag">
                    {{ cond }} <button type="button" @click="removeCondition(index)">&times;</button>
                  </span>
                </div>
              </div>
            </div>

            <div v-if="error" class="error-msg">{{ error }}</div>
          </div>
        </transition>

        <div class="form-actions">
          <button type="button" v-if="step > 1" @click="step--" class="btn-secondary">Atrás</button>
          <button type="submit" class="btn-primary" :disabled="loading" style="flex: 1">
            {{ step === 3 ? (loading ? 'Creando...' : 'Finalizar y Entrar') : 'Siguiente' }}
          </button>
        </div>
      </form>
      <div class="register-prompt" v-if="step === 1">
          ¿Ya tienes cuenta? <router-link to="/login" class="auth-link">Inicia sesión</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue';
import { useAuthStore } from '../stores/auth';
import { useRouter } from 'vue-router';

const authStore = useAuthStore();
const router = useRouter();

const step = ref(1);
const stepTitles = ['Identidad', 'Métricas', 'Estilo de Vida'];
const error = ref('');
const loading = ref(false);
const currentCondition = ref('');

const form = reactive({
  email: '',
  password: '',
  first_name: '',
  last_name: '',
  profile: {
    height_cm: null,
    weight_kg: null,
    date_of_birth: '',
    gender: 'FEMALE',
    physical_goal: 'WEIGHT_LOSS',
    activity_level: 'MODERATE',
    medical_conditions: []
  }
});

const addCondition = () => {
  if (currentCondition.value.trim() !== '') {
    form.profile.medical_conditions.push(currentCondition.value.trim());
    currentCondition.value = '';
  }
};

const removeCondition = (index) => {
  form.profile.medical_conditions.splice(index, 1);
};

const nextStep = async () => {
  if (step.value < 3) {
    step.value++;
  } else {
    // Submit form
    loading.value = true;
    error.value = '';
    try {
      await authStore.register(form);
      // Tras registro, autologin (o podemos redirigir a Login) pero aqui forzamos autostore login manual si hace falta:
      await authStore.login(form.email, form.password);
      router.push('/dashboard');
    } catch (err) {
      error.value = err.response?.data?.detail || "Ocurrió un error al registrar el usuario.";
    } finally {
      loading.value = false;
    }
  }
};
</script>

<style scoped>
.progress-bar {
  width: 100%;
  height: 6px;
  background: var(--glass-border);
  border-radius: 4px;
  margin-bottom: 2rem;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: var(--primary-color);
  transition: width 0.3s ease;
}

.form-row {
  display: flex;
  gap: 1rem;
}

.flex-1 {
  flex: 1;
}

.form-actions {
  display: flex;
  gap: 1rem;
  margin-top: 2rem;
}

.btn-secondary {
  padding: 0.875rem 1.5rem;
  background: transparent;
  color: var(--text-primary);
  border: 1px solid var(--glass-border);
  border-radius: 12px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  font-family: 'Inter', sans-serif;
}
.btn-secondary:hover {
  background: var(--glass-bg);
}

.goal-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.5rem;
}

.goal-card {
  padding: 1rem 0.5rem;
  background: rgba(15, 23, 42, 0.4);
  border: 1px solid var(--glass-border);
  border-radius: 8px;
  text-align: center;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.2s ease;
  user-select: none;
}

.goal-card.active {
  background: rgba(139, 92, 246, 0.2);
  border-color: var(--primary-color);
  color: #a78bfa;
}

.tags-container {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-top: 0.75rem;
}

.tag {
  background: rgba(16, 185, 129, 0.2);
  color: #34d399;
  padding: 0.35rem 0.75rem;
  border-radius: 100px;
  font-size: 0.8rem;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
}

.tag button {
  background: none;
  border: none;
  color: inherit;
  cursor: pointer;
  font-size: 1rem;
  display: flex;
  align-items: center;
}

.error-msg {
  color: var(--error);
  font-size: 0.875rem;
  margin-top: 1rem;
  text-align: center;
}

.slide-fade-enter-active,
.slide-fade-leave-active {
  transition: all 0.3s ease;
}
.slide-fade-enter-from {
  transform: translateX(20px);
  opacity: 0;
}
.slide-fade-leave-to {
  transform: translateX(-20px);
  opacity: 0;
}
.register-prompt {
  margin-top: 1.5rem;
  text-align: center;
  font-size: 0.9rem;
  color: var(--text-secondary);
}
</style>
