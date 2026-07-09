<template>
  <div>
    <div class="page-header">
      <h1 class="page-title">💧 Registro de Hidratación</h1>
      <p class="page-subtitle">La hidratación óptima mejora tu rendimiento y niveles de glucosa</p>
    </div>

    <div class="hydration-grid">
      <!-- Big Water Tracker -->
      <div class="glass-panel tracker-main">
        <div class="water-display">
          <div class="water-amount">{{ (glasses * 250 / 1000).toFixed(2) }}L</div>
          <div class="water-goal">de 2.0L meta diaria</div>
          <div class="water-visual">
            <div class="water-fill" :style="{ height: `${Math.min((glasses/8)*100, 100)}%` }"></div>
            <div class="water-marks">
              <span v-for="i in 8" :key="i" class="water-mark" :class="{ filled: i <= glasses }">
                💧
              </span>
            </div>
          </div>
        </div>
        <button class="btn-primary add-water-btn" @click="addGlass">
          ➕ Registrar un vaso (250ml)
        </button>
        <button v-if="glasses > 0" class="btn-secondary" style="margin-top: 0.75rem; width: 100%" @click="glasses--">
          Deshacer último
        </button>
      </div>

      <!-- Stats y Consejos -->
      <div class="stats-column">
        <div class="glass-panel stat-card">
          <div class="widget-title">📊 Tu progreso</div>
          <div class="stat-row"><span>Vasos bebidos</span><span class="stat-val">{{ glasses }} / 8</span></div>
          <div class="stat-row"><span>Porcentaje</span><span class="stat-val" style="color: #3b82f6">{{ Math.round((glasses/8)*100) }}%</span></div>
          <div class="stat-row"><span>Restante</span><span class="stat-val">{{ Math.max(0, 8 - glasses) }} vasos</span></div>
          <div class="stat-row"><span>Estimado final</span><span class="stat-val" :style="{ color: glasses >= 8 ? '#10b981' : '#f59e0b' }">
            {{ glasses >= 8 ? '✅ Meta lograda' : '⏳ En progreso' }}</span></div>
        </div>

        <div class="glass-panel tips-card">
          <div class="widget-title">💡 Recordatorios</div>
          <div class="tip-item" v-for="tip in waterTips" :key="tip">{{ tip }}</div>
        </div>

        <div class="glass-panel streak-card">
          <div class="widget-title">🔥 Racha Semanal</div>
          <div class="streak-days">
            <div v-for="(day, idx) in weekDays" :key="idx" class="streak-day" :class="{ done: day.done }">
              <span class="day-label">{{ day.name }}</span>
              <span class="day-icon">{{ day.done ? '✅' : '⬜' }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const glasses = ref(3);

const waterTips = [
  '🌅 Bebe un vaso al despertar antes del desayuno',
  '🍽️ Bebe un vaso antes de cada comida',
  '🏋️ Hidratate extra en días de entrenamiento (+500ml)',
  '🌙 Deja de beber 1h antes de dormir para mejor sueño',
];

const weekDays = ref([
  { name: 'L', done: true }, { name: 'M', done: true }, { name: 'X', done: true },
  { name: 'J', done: false }, { name: 'V', done: false }, { name: 'S', done: false },
  { name: 'D', done: false }
]);

const addGlass = () => {
  if (glasses.value < 12) glasses.value++;
};
</script>

<style scoped>
.hydration-grid { display: grid; grid-template-columns: 1fr 1.2fr; gap: 1.5rem; }
.stats-column { display: flex; flex-direction: column; gap: 1rem; }

.water-display { text-align: center; margin-bottom: 2rem; }
.water-amount { font-size: 3.5rem; font-weight: 800; color: #3b82f6; }
.water-goal { color: var(--text-secondary); font-size: 0.9rem; margin-bottom: 1.5rem; }

.water-visual {
  display: flex;
  justify-content: center;
  gap: 0.5rem;
  flex-wrap: wrap;
  margin: 1rem 0;
}
.water-mark {
  font-size: 1.8rem;
  opacity: 0.2;
  transition: all 0.3s ease;
  transform: scale(0.9);
}
.water-mark.filled {
  opacity: 1;
  transform: scale(1.15);
  filter: drop-shadow(0 0 8px rgba(59, 130, 246, 0.6));
}

.add-water-btn { margin-top: 1rem; }
.stat-row { display: flex; justify-content: space-between; align-items: center; padding: 0.75rem 0; border-bottom: 1px solid var(--panel-border); font-size: 0.9rem; color: var(--text-secondary); }
.stat-row:last-child { border-bottom: none; }
.stat-val { font-weight: 700; color: var(--text-primary); }

.tip-item { font-size: 0.875rem; color: var(--text-secondary); padding: 0.5rem 0; border-bottom: 1px solid var(--panel-border); }
.tip-item:last-child { border-bottom: none; }

.streak-days { display: flex; justify-content: space-between; gap: 0.5rem; margin-top: 0.5rem; }
.streak-day { display: flex; flex-direction: column; align-items: center; gap: 0.25rem; flex: 1; }
.day-label { font-size: 0.7rem; font-weight: 600; color: var(--text-secondary); text-transform: uppercase; }
.day-icon { font-size: 1.3rem; }
</style>
