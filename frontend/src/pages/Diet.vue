<template>
  <div>
    <div class="page-header">
      <h1 class="page-title">🥗 Plan de Dieta Inteligente</h1>
      <p class="page-subtitle">Personalizado según tu bioperfil y niveles de glucosa en tiempo real</p>
    </div>

    <div v-if="loading" class="loading-state">Cargando tu plan personalizado...</div>

    <div v-else>
      <!-- Totales Macro -->
      <div class="macros-bar glass-panel">
        <div class="macro-item">
          <span class="macro-val">{{ plan.totals?.calories }}</span>
          <span class="macro-label">Kcal / día</span>
        </div>
        <div class="macro-divider"></div>
        <div class="macro-item">
          <span class="macro-val" style="color: #f59e0b">{{ plan.totals?.protein }}g</span>
          <span class="macro-label">Proteína</span>
        </div>
        <div class="macro-divider"></div>
        <div class="macro-item">
          <span class="macro-val" style="color: #3b82f6">{{ plan.totals?.carbs }}g</span>
          <span class="macro-label">Carbohidratos</span>
        </div>
        <div class="macro-divider"></div>
        <div class="macro-item">
          <span class="macro-val" style="color: #ef4444">{{ plan.totals?.fat }}g</span>
          <span class="macro-label">Grasas</span>
        </div>
      </div>

      <!-- Alertas glucosa -->
      <div v-if="plan.glucose_tips?.length > 0" class="glucose-alerts">
        <div v-for="tip in plan.glucose_tips" :key="tip" class="glucose-alert-item">{{ tip }}</div>
      </div>

      <!-- Comidas -->
      <div class="meals-timeline">
        <div v-for="(meal, idx) in plan.meals" :key="idx" class="meal-card glass-panel"
             :class="{ 'meal-current': isCurrentMeal(meal.time) }">
          <div class="meal-time-badge">{{ meal.time }}</div>
          <div class="meal-body">
            <div class="meal-header">
              <span class="meal-emoji-lg">{{ meal.emoji }}</span>
              <div>
                <h3 class="meal-title">{{ meal.meal }}</h3>
                <div class="meal-foods-list">{{ meal.foods.join(' · ') }}</div>
              </div>
              <div class="meal-calories">{{ meal.calories }} kcal</div>
            </div>
            <div class="meal-macros">
              <span class="macro-tag protein">🥩 {{ meal.protein }}g proteína</span>
              <span class="macro-tag carbs">🌾 {{ meal.carbs }}g carbos</span>
              <span class="macro-tag fat">🫒 {{ meal.fat }}g grasas</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import api from '../services/api';

const plan = ref({});
const loading = ref(true);

const isCurrentMeal = (time) => {
  const hour = new Date().getHours();
  return parseInt(time) <= hour && parseInt(time) + 3 > hour;
};

onMounted(async () => {
  try {
    const r = await api.get('/diet/plan');
    plan.value = r.data;
  } finally {
    loading.value = false;
  }
});
</script>

<style scoped>
.loading-state { text-align: center; color: var(--text-secondary); padding: 4rem; }

.macros-bar {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0;
  margin-bottom: 1.5rem;
  padding: 1.5rem 2rem;
}
.macro-item { text-align: center; flex: 1; }
.macro-val { display: block; font-size: 2rem; font-weight: 800; color: var(--text-primary); }
.macro-label { font-size: 0.75rem; color: var(--text-secondary); text-transform: uppercase; letter-spacing: 0.05em; }
.macro-divider { width: 1px; background: var(--panel-border); height: 50px; margin: 0 1rem; }

.glucose-alerts { margin-bottom: 1.5rem; display: flex; flex-direction: column; gap: 0.5rem; }
.glucose-alert-item {
  background: rgba(245, 158, 11, 0.1);
  border: 1px solid rgba(245, 158, 11, 0.25);
  border-radius: 12px;
  padding: 0.875rem 1.25rem;
  color: #fbbf24;
  font-size: 0.9rem;
}

.meals-timeline { display: flex; flex-direction: column; gap: 1rem; }

.meal-card {
  display: flex;
  gap: 1.5rem;
  align-items: flex-start;
  transition: border-color 0.3s;
}
.meal-card.meal-current {
  border-color: var(--primary);
  background: rgba(139, 92, 246, 0.07);
}
.meal-time-badge {
  background: rgba(139, 92, 246, 0.15);
  color: #a78bfa;
  padding: 0.4rem 0.75rem;
  border-radius: 8px;
  font-size: 0.85rem;
  font-weight: 700;
  white-space: nowrap;
  border: 1px solid rgba(139, 92, 246, 0.25);
}
.meal-body { flex: 1; }
.meal-header { display: flex; align-items: center; gap: 1rem; margin-bottom: 0.75rem; }
.meal-emoji-lg { font-size: 2.2rem; }
.meal-title { font-size: 1.1rem; font-weight: 700; }
.meal-foods-list { font-size: 0.85rem; color: var(--text-secondary); margin-top: 0.2rem; }
.meal-calories { margin-left: auto; font-size: 1.2rem; font-weight: 800; color: var(--accent); }
.meal-macros { display: flex; gap: 0.75rem; flex-wrap: wrap; }
.macro-tag {
  padding: 0.3rem 0.75rem;
  border-radius: 99px;
  font-size: 0.8rem;
  font-weight: 600;
}
.macro-tag.protein { background: rgba(245, 158, 11, 0.15); color: #fbbf24; }
.macro-tag.carbs { background: rgba(59, 130, 246, 0.15); color: #60a5fa; }
.macro-tag.fat { background: rgba(239, 68, 68, 0.15); color: #f87171; }
</style>
