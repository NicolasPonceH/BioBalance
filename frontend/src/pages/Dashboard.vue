<template>
  <div>
    <div class="page-header">
      <h1 class="page-title">🏠 Centro de Control</h1>
      <p class="page-subtitle">Bienvenido — Tu salud en tiempo real</p>
    </div>

    <div class="dashboard-grid">
      <!-- Biosensor de Glucosa -->
      <div class="glass-panel glucose-card">
        <div class="widget-title">📡 Biosensor de Glucosa (Tiempo Real) <span class="pulse-dot"></span></div>
        <div class="metric-big" :class="{ 'warn': currentGlucose > 120 || currentGlucose < 80 }">
          {{ currentGlucose.toFixed(1) }} <span class="unit">mg/dL</span>
        </div>
        <canvas ref="chartCanvas" class="glucose-canvas"></canvas>
        <div class="glucose-status" :class="{ warn: currentGlucose > 120 || currentGlucose < 80 }">
          {{ currentGlucose > 120 ? '⚠️ Nivel elevado' : currentGlucose < 80 ? '⚠️ Nivel bajo' : '✅ Niveles normales' }}
        </div>
      </div>

      <!-- Widgets de Resumen Diario -->
      <div class="summary-column">
        <div class="glass-panel widget-card">
          <div class="widget-title">💧 Hidratación</div>
          <div class="ring-container">
            <div class="ring-stat">
              <span class="ring-val" style="color: #3b82f6">{{ waterGlasses }}/8</span>
              <span class="ring-label">vasos</span>
            </div>
          </div>
          <div class="progress-track">
            <div class="progress-fill-blue" :style="{ width: `${(waterGlasses/8)*100}%` }"></div>
          </div>
        </div>

        <div class="glass-panel widget-card">
          <div class="widget-title">🏃 Actividad</div>
          <div class="ring-stat">
            <span class="ring-val" style="color: #10b981">{{ steps.toLocaleString() }}</span>
            <span class="ring-label">pasos hoy</span>
          </div>
          <div class="progress-track">
            <div class="progress-fill-green" :style="{ width: `${Math.min((steps/10000)*100, 100)}%` }"></div>
          </div>
        </div>

        <div class="glass-panel widget-card">
          <div class="widget-title">😴 Sueño</div>
          <div class="ring-stat">
            <span class="ring-val" style="color: #a78bfa">7.5h</span>
            <span class="ring-label">anoche</span>
          </div>
          <div class="progress-track">
            <div class="progress-fill-purple" :style="{ width: '94%' }"></div>
          </div>
        </div>
      </div>

      <!-- IA Recommendation -->
      <div class="glass-panel ai-card">
        <div class="widget-title">🤖 Recomendación IA</div>
        <p class="ai-message">{{ aiMessage }}</p>
        <div class="ai-actions">
          <button class="btn-nav" @click="$router.push('/diet')">🥗 Ver Mi Dieta</button>
          <button class="btn-nav accent-green" @click="$router.push('/scanner')">📷 Escanear Comida</button>
        </div>
      </div>

      <!-- Próxima comida -->
      <div class="glass-panel next-meal-card">
        <div class="widget-title">⏰ Próxima Comida</div>
        <div class="meal-info">
          <span class="meal-emoji">{{ nextMeal.emoji }}</span>
          <div>
            <div class="meal-name">{{ nextMeal.meal }} — {{ nextMeal.time }}</div>
            <div class="meal-foods">{{ nextMeal.foods?.join(', ') }}</div>
          </div>
          <div class="meal-cal">{{ nextMeal.calories }} kcal</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import api from '../services/api';

const currentGlucose = ref(95.0);
const glucoseHistory = ref(Array(50).fill(95.0));
const chartCanvas = ref(null);
const waterGlasses = ref(3);
const steps = ref(6240);
const aiMessage = ref('Cargando tu análisis personalizado...');
const nextMeal = ref({ meal: 'Cargando...', time: '', emoji: '🍽️', foods: [], calories: 0 });

let ws = null;

const drawChart = () => {
  const canvas = chartCanvas.value;
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const w = canvas.width;
  const h = canvas.height;
  ctx.clearRect(0, 0, w, h);

  const data = glucoseHistory.value;
  const step = w / (data.length - 1);
  const min = 60, max = 160;

  // Gradient fill
  ctx.beginPath();
  data.forEach((v, i) => {
    const x = i * step;
    const y = h - ((v - min) / (max - min)) * h;
    i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
  });

  const isWarn = currentGlucose.value > 120 || currentGlucose.value < 80;
  const lineColor = isWarn ? '#ef4444' : '#10b981';

  ctx.strokeStyle = lineColor;
  ctx.lineWidth = 3;
  ctx.lineJoin = 'round';
  ctx.stroke();

  // Fill area
  ctx.lineTo(w, h);
  ctx.lineTo(0, h);
  ctx.closePath();
  const grad = ctx.createLinearGradient(0, 0, 0, h);
  grad.addColorStop(0, lineColor + '44');
  grad.addColorStop(1, 'transparent');
  ctx.fillStyle = grad;
  ctx.fill();
};

const loadDietData = async () => {
  try {
    const r = await api.get('/diet/plan');
    const hour = new Date().getHours();
    const meals = r.data.meals;
    const next = meals.find(m => parseInt(m.time) > hour) || meals[0];
    nextMeal.value = next;

    // Generate AI message
    const tips = r.data.glucose_tips;
    if (tips.length > 0) {
      aiMessage.value = tips[0];
    } else if (r.data.goal === 'WEIGHT_LOSS') {
      aiMessage.value = '📉 Tu glucosa está estable. Buen momento para un snack proteico antes de las 4pm.';
    } else if (r.data.goal === 'MUSCLE_GAIN') {
      aiMessage.value = '💪 Tu biosensor indica buena energía. ¡Perfecto para entrenar en las próximas 2 horas!';
    } else {
      aiMessage.value = '✅ Tus métricas están en zona óptima. Sigue tu plan de mantenimiento.';
    }
  } catch (e) { /* ignore */ }
};

onMounted(() => {
  if (chartCanvas.value) {
    chartCanvas.value.width = chartCanvas.value.offsetWidth || 500;
    chartCanvas.value.height = 120;
  }

  ws = new WebSocket('ws://127.0.0.1:8000/api/v1/telemetry/stream');
  ws.onmessage = (e) => {
    const payload = JSON.parse(e.data);
    currentGlucose.value = payload.value;
    glucoseHistory.value.push(payload.value);
    if (glucoseHistory.value.length > 50) glucoseHistory.value.shift();
    drawChart();
  };

  loadDietData();

  // Simulate step counter ticking
  setInterval(() => { steps.value += Math.floor(Math.random() * 3); }, 3000);
});

onUnmounted(() => { if (ws) ws.close(); });
</script>

<style scoped>
.dashboard-grid {
  display: grid;
  grid-template-columns: 1.4fr 0.6fr;
  grid-template-rows: auto auto;
  gap: 1.25rem;
}
.glucose-card { grid-column: 1; grid-row: 1; }
.summary-column { grid-column: 2; grid-row: 1 / 3; display: flex; flex-direction: column; gap: 1rem; }
.ai-card { grid-column: 1; grid-row: 2; }
.next-meal-card { grid-column: 1; }

.metric-big { font-size: 3.5rem; font-weight: 800; color: var(--secondary); line-height: 1; margin-bottom: 1rem; }
.metric-big.warn { color: var(--error); }
.unit { font-size: 1.2rem; color: var(--text-secondary); font-weight: 500; }

.glucose-canvas { width: 100%; height: 120px; border-radius: 10px; }
.glucose-status { font-size: 0.85rem; color: var(--text-secondary); margin-top: 0.75rem; text-align: right; }
.glucose-status.warn { color: var(--error); }

.widget-card { padding: 1.25rem; }
.ring-container { display: flex; justify-content: center; margin: 0.5rem 0; }
.ring-stat { display: flex; flex-direction: column; align-items: center; margin-bottom: 0.75rem; }
.ring-val { font-size: 1.8rem; font-weight: 800; }
.ring-label { font-size: 0.75rem; color: var(--text-secondary); }

.progress-track { height: 6px; background: rgba(255,255,255,0.08); border-radius: 99px; overflow: hidden; }
.progress-fill-blue { height: 100%; background: #3b82f6; border-radius: 99px; transition: width 1s ease; }
.progress-fill-green { height: 100%; background: #10b981; border-radius: 99px; transition: width 1s ease; }
.progress-fill-purple { height: 100%; background: #8b5cf6; border-radius: 99px; }

.ai-message { font-size: 1.05rem; line-height: 1.6; color: var(--text-primary); margin-bottom: 1.5rem; }
.ai-actions { display: flex; gap: 0.75rem; flex-wrap: wrap; }
.btn-nav {
  padding: 0.6rem 1rem;
  border-radius: 10px;
  border: 1px solid var(--panel-border);
  background: rgba(139, 92, 246, 0.15);
  color: #a78bfa;
  cursor: pointer;
  font-family: 'Inter', sans-serif;
  font-size: 0.85rem;
  font-weight: 600;
  transition: all 0.2s;
}
.btn-nav:hover { background: rgba(139, 92, 246, 0.3); }
.btn-nav.accent-green { background: rgba(16, 185, 129, 0.15); color: #34d399; border-color: rgba(16, 185, 129, 0.3); }
.btn-nav.accent-green:hover { background: rgba(16, 185, 129, 0.3); }

.meal-info { display: flex; align-items: center; gap: 1rem; }
.meal-emoji { font-size: 2.5rem; }
.meal-name { font-size: 1rem; font-weight: 600; }
.meal-foods { font-size: 0.8rem; color: var(--text-secondary); margin-top: 0.25rem; }
.meal-cal { margin-left: auto; font-size: 1.1rem; font-weight: 700; color: var(--accent); }
</style>
