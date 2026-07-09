<template>
  <div class="bio-layout">
    <div class="content-panel">
      <h1>Plan de Dieta Personalizado</h1>
      <p>Módulo clínico de nutrición basado en tu perfil biológico.</p>
      <div v-if="loading">Cargando meta calórica...</div>
      <div v-else class="diet-card">
        <h2>Meta Diaria: {{ dietPlan?.daily_calories || 2000 }} kcal</h2>
        <div class="macros-grid">
          <div>Proteína: {{ dietPlan?.protein_target_g || 100 }}g</div>
          <div>Carbos: {{ dietPlan?.carbs_target_g || 200 }}g</div>
          <div>Grasas: {{ dietPlan?.fat_target_g || 50 }}g</div>
        </div>
      </div>
    </div>
  </div>
</template>
<script setup>
import { ref, onMounted } from 'vue';
import api from '../services/api';

const loading = ref(true);
const dietPlan = ref(null);

onMounted(async () => {
  try {
    const { data } = await api.get('/diet/plan');
    dietPlan.value = data.diet_plan || null;
  } catch (error) {
    console.error('Error fetching diet plan:', error);
  } finally {
    loading.value = false;
  }
});
</script>
<style scoped>
.content-panel { padding: 40px; color: white; }
.diet-card { background: rgba(255,255,255,0.05); padding: 20px; border-radius: 12px; margin-top: 20px; }
.macros-grid { display: flex; gap: 20px; margin-top: 10px; }
</style>
