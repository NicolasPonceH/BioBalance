<template>
  <div class="scanner-wrapper">
    <div class="glass-panel main-panel">
      <div class="scanner-header">
        <button @click="$router.push('/dashboard')" class="btn-back">⬅ Volver al Dashboard</button>
        <h1 class="scanner-title">Escáner Nutricional IA</h1>
        <p class="scanner-subtitle">Reconocimiento visual impulsado por Clarifai</p>
      </div>

      <!-- STEP 1: Inicio — elegir cámara o subir foto -->
      <div class="step-area" v-if="step === 'idle'">
        <div class="method-grid">
          <button class="method-card" @click="activateCamera" id="btn-open-camera">
            <div class="method-icon">📷</div>
            <span class="method-title">Usar Cámara</span>
            <span class="method-desc">Captura tu plato en tiempo real</span>
          </button>
          <button class="method-card" @click="triggerFileInput" id="btn-upload-photo">
            <div class="method-icon">🖼️</div>
            <span class="method-title">Subir Foto</span>
            <span class="method-desc">Selecciona una imagen del dispositivo</span>
          </button>
        </div>
        <input ref="fileInput" type="file" accept="image/*" hidden @change="handleFileUpload" />

        <!-- Error de permisos -->
        <div class="permission-error" v-if="cameraError">
          <span class="error-icon">🚫</span>
          <p>{{ cameraError }}</p>
          <button class="btn-secondary" @click="cameraError = null">Intentar de nuevo</button>
        </div>
      </div>

      <!-- STEP 2: Vista de cámara en vivo -->
      <div class="step-area camera-step" v-if="step === 'camera'">
        <div class="video-container">
          <video ref="videoRef" autoplay playsinline class="camera-video" id="camera-stream"></video>
          <div class="camera-overlay">
            <div class="scan-corner tl"></div>
            <div class="scan-corner tr"></div>
            <div class="scan-corner bl"></div>
            <div class="scan-corner br"></div>
          </div>
          <p class="camera-hint">Centra tu plato dentro del marco</p>
        </div>
        <div class="camera-controls">
          <button class="btn-secondary" @click="stopCamera">✖ Cancelar</button>
          <button class="btn-capture" @click="capturePhoto" id="btn-capture">
            <span class="shutter-ring">
              <span class="shutter-dot"></span>
            </span>
          </button>
          <div style="width:120px"></div>
        </div>
      </div>

      <!-- STEP 3: Preview + Confirmar análisis -->
      <div class="step-area" v-if="step === 'preview'">
        <div class="preview-container">
          <img :src="capturedImage" alt="Foto capturada" class="preview-img" />
          <div class="preview-badge">
            <span>📸 Foto lista para analizar</span>
          </div>
        </div>
        <div class="preview-actions">
          <button class="btn-secondary" @click="retake" id="btn-retake">🔄 Tomar otra</button>
          <button class="btn-primary" @click="analyzeWithGemini" id="btn-analyze">
            🧠 Analizar plato
          </button>
        </div>
      </div>

      <!-- STEP 4: Analizando -->
      <div class="step-area analyzing-step" v-if="step === 'analyzing'">
        <div class="preview-container dimmed">
          <img :src="capturedImage" alt="Analizando" class="preview-img" />
          <div class="scanning-overlay">
            <div class="scanner-laser"></div>
          </div>
        </div>
        <div class="analyzing-status">
          <div class="gemini-pulse">
            <div class="pulse-ring"></div>
            <div class="pulse-ring delay1"></div>
            <div class="gemini-logo">✦</div>
          </div>
          <p class="analyzing-text">{{ analyzingText }}</p>
        </div>
      </div>

      <!-- STEP 5: Resultado de Gemini -->
      <div class="step-area result-step" v-if="step === 'result' && scanResult">

        <!-- ── VEREDICTO CALÓRICO (lo más importante, primero) ───────────── -->
        <div class="calorie-verdict-banner"
             :class="scanResult.calorie_verdict === 'EXCEDE_EL_LIMITE' ? 'verdict-excede' : 'verdict-ok'"
             v-if="scanResult.calorie_verdict && scanResult.calorie_verdict !== 'DESCONOCIDO'">
          <div class="verdict-icon">
            {{ scanResult.calorie_verdict === 'EXCEDE_EL_LIMITE' ? '⚠️' : '✅' }}
          </div>
          <div class="verdict-content">
            <div class="verdict-title">
              {{ scanResult.calorie_verdict === 'EXCEDE_EL_LIMITE' ? 'EXCEDE TU LÍMITE CALÓRICO' : 'DENTRO DE TU LÍMITE CALÓRICO' }}
            </div>
            <div class="verdict-detail">{{ scanResult.calorie_verdict_detail }}</div>
          </div>
        </div>

        <div class="result-header">
          <div class="result-thumbnail">
            <img :src="capturedImage" alt="Plato analizado" />
          </div>
          <div class="result-title-area">
            <div class="gemini-badge">✦ Visto por Clarifai & Edamam</div>
            <h2 class="food-name">{{ scanResult.food }}</h2>
            <div class="food-meta">
              <span class="portion-tag">{{ scanResult.portion }}</span>
              <span class="cuisine-tag" v-if="scanResult.cuisine_type">🍽️ {{ scanResult.cuisine_type }}</span>
            </div>
          </div>
        </div>

        <!-- Ingredientes detectados -->
        <div class="ingredients-row" v-if="scanResult.ingredients && scanResult.ingredients.length">
          <span class="ingredient-chip" v-for="(ing, i) in scanResult.ingredients" :key="i">{{ ing }}</span>
        </div>

        <!-- Macros Grid -->
        <div class="macros-grid">
          <div class="macro-box calories">
            <span class="macro-val">{{ scanResult.macros.calories }}</span>
            <span class="macro-label">Kcal</span>
          </div>
          <div class="macro-box protein">
            <span class="macro-val">{{ scanResult.macros.protein }}g</span>
            <span class="macro-label">Proteína</span>
          </div>
          <div class="macro-box carbs">
            <span class="macro-val">{{ scanResult.macros.carbs }}g</span>
            <span class="macro-label">Carbohidratos</span>
          </div>
          <div class="macro-box fat">
            <span class="macro-val">{{ scanResult.macros.fat }}g</span>
            <span class="macro-label">Grasas</span>
          </div>
        </div>

        <!-- Barra visual de macros -->
        <div class="macro-bar-container">
          <div class="macro-bar-label">Distribución calórica de macros</div>
          <div class="macro-bar">
            <div class="bar-segment bar-protein" :style="{ width: proteinPct + '%' }"></div>
            <div class="bar-segment bar-carbs"   :style="{ width: carbsPct + '%' }"></div>
            <div class="bar-segment bar-fat"     :style="{ width: fatPct + '%' }"></div>
          </div>
          <div class="bar-legend">
            <span><i class="legend-dot protein-dot"></i> Proteína {{ proteinPct }}%</span>
            <span><i class="legend-dot carbs-dot"></i> Carbos {{ carbsPct }}%</span>
            <span><i class="legend-dot fat-dot"></i> Grasa {{ fatPct }}%</span>
          </div>
        </div>

        <!-- ── Compatibilidad con la dieta ─────────────────────────────── -->
        <div class="compat-card" :class="compatClass">
          <div class="compat-header">
            <span class="compat-icon">{{ compatIcon }}</span>
            <div>
              <div class="compat-title">Compatibilidad con tu dieta</div>
              <div class="compat-badge" :class="compatClass + '-badge'">{{ scanResult.diet_compatibility }}</div>
            </div>
          </div>
          <p class="compat-reason">{{ scanResult.diet_compatibility_reason }}</p>
          <div class="daily-pct-row" v-if="scanResult.daily_calories_pct">
            <span class="pct-text">{{ scanResult.daily_calories_pct }}% de tus calorías diarias</span>
            <div class="pct-bar-bg">
              <div class="pct-bar-fill" :style="{ width: Math.min(scanResult.daily_calories_pct, 100) + '%', background: pctBarColor }"></div>
            </div>
          </div>
        </div>

        <!-- ── Impacto en el objetivo ──────────────────────────────────── -->
        <div class="impact-card" v-if="scanResult.impact_on_goal">
          <div class="impact-icon">🎯</div>
          <div>
            <div class="impact-title">Impacto en tu objetivo</div>
            <p class="impact-text">{{ scanResult.impact_on_goal }}</p>
          </div>
        </div>

        <!-- ── Alertas médicas ─────────────────────────────────────────── -->
        <div class="medical-alerts-block" v-if="scanResult.medical_alerts && scanResult.medical_alerts.filter(a => a).length">
          <h3>🏥 Alertas Médicas</h3>
          <div class="medical-alert-item" v-for="(alert, i) in scanResult.medical_alerts.filter(a => a)" :key="i">
            ⚕️ {{ alert }}
          </div>
        </div>

        <!-- ── Sustituciones de ingredientes ──────────────────────────── -->
        <div class="substitutions-block" v-if="scanResult.substitutions && scanResult.substitutions.length">
          <h3>🔄 Sustituciones para tu Plan Alimentario</h3>
          <p class="subs-intro">Pequeños cambios para alinear este plato a tu objetivo:</p>
          <div class="sub-item" v-for="(sub, i) in scanResult.substitutions" :key="i">
            <div class="sub-swap">
              <span class="sub-original">{{ sub.original }}</span>
              <span class="sub-arrow">→</span>
              <span class="sub-replacement">{{ sub.replacement }}</span>
            </div>
            <p class="sub-reason">{{ sub.reason }}</p>
          </div>
        </div>

        <!-- ── Recomendaciones del Bioperfil ──────────────────────────── -->
        <div class="recommendations">
          <h3>🔬 Análisis del Bioperfil</h3>
          <ul>
            <li v-for="(rec, idx) in scanResult.recommendations" :key="idx"
                :class="{
                  'alert-warn': rec.includes('⚠️') || rec.includes('🚫'),
                  'alert-ok':   rec.includes('✅'),
                  'alert-tip':  rec.includes('💡') || rec.includes('🎯') || rec.includes('🔄') || rec.includes('🏥') || rec.includes('⚕️')
                }">
              {{ rec }}
            </li>
          </ul>
        </div>

        <div class="result-actions">
          <button @click="resetScan" class="btn-primary" id="btn-scan-again">📷 Escanear otro plato</button>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed, onUnmounted } from 'vue';
import api from '../services/api';

// Estado de la máquina de estados del scanner
const step = ref('idle');         // idle | camera | preview | analyzing | result
const scanResult = ref(null);
const capturedImage = ref(null);
const cameraError = ref(null);
const analyzingText = ref('Enviando imagen a Clarifai...');

const videoRef = ref(null);
const fileInput = ref(null);
let mediaStream = null;

// Textos rotativos durante el análisis
const analyzingTexts = [
  'Enviando imagen a Clarifai...',
  'Clarifai identificando ingredientes...',
  'Consultando macros en Edamam...',
  'Personalizando con tu Bioperfil...',
  'Generando recomendaciones...',
];
let analyzingInterval = null;

// ─── Cámara ──────────────────────────────────────────────────────────────────

const activateCamera = async () => {
  cameraError.value = null;
  try {
    mediaStream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: 'environment', width: { ideal: 1280 }, height: { ideal: 720 } }
    });
    step.value = 'camera';
    // Esperar que el DOM monte el <video>
    await new Promise(r => setTimeout(r, 100));
    if (videoRef.value) {
      videoRef.value.srcObject = mediaStream;
    }
  } catch (err) {
    if (err.name === 'NotAllowedError') {
      cameraError.value = 'Permiso de cámara denegado. Por favor, permite el acceso en la configuración de tu navegador.';
    } else if (err.name === 'NotFoundError') {
      cameraError.value = 'No se encontró ninguna cámara en este dispositivo.';
    } else {
      cameraError.value = `Error al acceder a la cámara: ${err.message}`;
    }
  }
};

const stopCamera = () => {
  if (mediaStream) {
    mediaStream.getTracks().forEach(t => t.stop());
    mediaStream = null;
  }
  step.value = 'idle';
};

const capturePhoto = () => {
  const video = videoRef.value;
  if (!video) return;

  const canvas = document.createElement('canvas');
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  canvas.getContext('2d').drawImage(video, 0, 0);

  capturedImage.value = canvas.toDataURL('image/jpeg', 0.9);
  stopCamera();
  step.value = 'preview';
};

// ─── Subir archivo ───────────────────────────────────────────────────────────

const triggerFileInput = () => {
  fileInput.value?.click();
};

const handleFileUpload = (event) => {
  const file = event.target.files[0];
  if (!file) return;

  const reader = new FileReader();
  reader.onload = (e) => {
    capturedImage.value = e.target.result;
    step.value = 'preview';
  };
  reader.readAsDataURL(file);
};

// ─── Análisis con Gemini ─────────────────────────────────────────────────────

const analyzeWithGemini = async () => {
  step.value = 'analyzing';
  scanResult.value = null;

  // Rotación de textos de estado
  let textIdx = 0;
  analyzingText.value = analyzingTexts[0];
  analyzingInterval = setInterval(() => {
    textIdx = (textIdx + 1) % analyzingTexts.length;
    analyzingText.value = analyzingTexts[textIdx];
  }, 1800);

  try {
    const response = await api.post('/scan/', { image_base64: capturedImage.value });
    scanResult.value = response.data;
    step.value = 'result';
  } catch (err) {
    console.error(err);
    cameraError.value = 'Error al contactar con la IA. Inténtalo de nuevo.';
    step.value = 'idle';
  } finally {
    clearInterval(analyzingInterval);
  }
};

// ─── Utilidades ──────────────────────────────────────────────────────────────

const retake = () => {
  capturedImage.value = null;
  step.value = 'idle';
};

const resetScan = () => {
  scanResult.value = null;
  capturedImage.value = null;
  cameraError.value = null;
  step.value = 'idle';
};

// Porcentajes para barra visual de macros (basados en calorías por macro)
const proteinPct = computed(() => {
  if (!scanResult.value) return 0;
  const { protein, carbs, fat } = scanResult.value.macros;
  const total = protein * 4 + carbs * 4 + fat * 9;
  return total ? Math.round((protein * 4 / total) * 100) : 0;
});
const carbsPct = computed(() => {
  if (!scanResult.value) return 0;
  const { protein, carbs, fat } = scanResult.value.macros;
  const total = protein * 4 + carbs * 4 + fat * 9;
  return total ? Math.round((carbs * 4 / total) * 100) : 0;
});
const fatPct = computed(() => {
  if (!scanResult.value) return 0;
  return 100 - proteinPct.value - carbsPct.value;
});

// Compatibilidad con la dieta
const compatClass = computed(() => {
  const c = scanResult.value?.diet_compatibility;
  if (c === 'ALTO') return 'compat-high';
  if (c === 'BAJO') return 'compat-low';
  return 'compat-mid';
});
const compatIcon = computed(() => {
  const c = scanResult.value?.diet_compatibility;
  if (c === 'ALTO') return '✅';
  if (c === 'BAJO') return '🚫';
  return '⚠️';
});
const pctBarColor = computed(() => {
  const pct = scanResult.value?.daily_calories_pct || 0;
  if (pct <= 30) return '#6ee7b7';
  if (pct <= 45) return '#fbbf24';
  return '#f87171';
});

// Limpiar stream si el componente se desmonta
onUnmounted(() => {
  stopCamera();
  clearInterval(analyzingInterval);
});
</script>

<style scoped>
/* ─── Layout ─────────────────────────────────────────────────────────────── */
.scanner-wrapper {
  width: 100%;
  max-width: 860px;
  padding: 1rem;
}
.scanner-header {
  margin-bottom: 2rem;
}
.btn-back {
  background: transparent;
  border: none;
  color: var(--text-secondary);
  cursor: pointer;
  font-family: inherit;
  font-size: 0.95rem;
  padding: 0;
  transition: color 0.2s;
}
.btn-back:hover { color: var(--primary-color); }
.scanner-title {
  font-size: 2rem;
  font-weight: 800;
  margin: 0.75rem 0 0.25rem;
  background: linear-gradient(135deg, #a78bfa, #6ee7b7);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}
.scanner-subtitle {
  color: var(--text-secondary);
  font-size: 1rem;
  margin: 0;
}

/* ─── Step area ───────────────────────────────────────────────────────────── */
.step-area { animation: fadeIn 0.35s ease; }
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(12px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* ─── Step 1: Método ──────────────────────────────────────────────────────── */
.method-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
  margin-top: 1rem;
}
.method-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.75rem;
  padding: 2.5rem 1.5rem;
  background: rgba(139, 92, 246, 0.07);
  border: 2px dashed rgba(139, 92, 246, 0.3);
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.25s ease;
  color: inherit;
  font-family: inherit;
}
.method-card:hover {
  border-color: var(--primary-color);
  background: rgba(139, 92, 246, 0.15);
  transform: translateY(-4px);
}
.method-icon { font-size: 3rem; }
.method-title { font-size: 1.15rem; font-weight: 700; color: white; }
.method-desc  { font-size: 0.85rem; color: var(--text-secondary); text-align: center; }

/* ─── Error de permisos ────────────────────────────────────────────────────── */
.permission-error {
  margin-top: 1.5rem;
  padding: 1.5rem;
  border-radius: 16px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  text-align: center;
  color: #fca5a5;
}
.error-icon { font-size: 2rem; display: block; margin-bottom: 0.5rem; }

/* ─── Step 2: Cámara en vivo ──────────────────────────────────────────────── */
.camera-step { display: flex; flex-direction: column; gap: 1.5rem; }
.video-container {
  position: relative;
  border-radius: 20px;
  overflow: hidden;
  background: #000;
  aspect-ratio: 16/9;
}
.camera-video { width: 100%; height: 100%; object-fit: cover; display: block; }
.camera-overlay {
  position: absolute;
  inset: 0;
  pointer-events: none;
}
.scan-corner {
  position: absolute;
  width: 28px;
  height: 28px;
  border-color: var(--primary-color);
  border-style: solid;
  opacity: 0.9;
}
.tl { top: 16px; left: 16px; border-width: 3px 0 0 3px; border-radius: 6px 0 0 0; }
.tr { top: 16px; right: 16px; border-width: 3px 3px 0 0; border-radius: 0 6px 0 0; }
.bl { bottom: 16px; left: 16px; border-width: 0 0 3px 3px; border-radius: 0 0 0 6px; }
.br { bottom: 16px; right: 16px; border-width: 0 3px 3px 0; border-radius: 0 0 6px 0; }
.camera-hint {
  position: absolute;
  bottom: 12px;
  left: 50%;
  transform: translateX(-50%);
  color: rgba(255,255,255,0.7);
  font-size: 0.8rem;
  background: rgba(0,0,0,0.5);
  padding: 4px 12px;
  border-radius: 20px;
  white-space: nowrap;
}
.camera-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.btn-capture {
  width: 72px; height: 72px;
  border-radius: 50%;
  background: transparent;
  border: 3px solid var(--primary-color);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: transform 0.15s ease;
}
.btn-capture:hover { transform: scale(1.08); }
.shutter-ring {
  width: 56px; height: 56px;
  border-radius: 50%;
  background: var(--primary-color);
  display: flex;
  align-items: center;
  justify-content: center;
}
.shutter-dot {
  width: 40px; height: 40px;
  border-radius: 50%;
  background: white;
}

/* ─── Step 3: Preview ──────────────────────────────────────────────────────── */
.preview-container {
  position: relative;
  border-radius: 20px;
  overflow: hidden;
  border: 2px solid rgba(139, 92, 246, 0.3);
}
.preview-img {
  width: 100%;
  max-height: 420px;
  object-fit: cover;
  display: block;
}
.preview-badge {
  position: absolute;
  top: 14px;
  left: 14px;
  background: rgba(0,0,0,0.65);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255,255,255,0.15);
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 0.85rem;
  color: #a78bfa;
}
.preview-actions {
  display: flex;
  gap: 1rem;
  margin-top: 1.25rem;
}
.preview-actions .btn-primary, .preview-actions .btn-secondary { flex: 1; }

/* ─── Step 4: Analizando ─────────────────────────────────────────────────── */
.analyzing-step { display: flex; flex-direction: column; gap: 1.5rem; }
.dimmed { opacity: 0.5; filter: blur(1px); }
.scanning-overlay {
  position: absolute;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
}
.scanner-laser {
  position: absolute;
  top: 0; left: 0;
  width: 100%; height: 4px;
  background: linear-gradient(90deg, transparent, var(--primary-color), transparent);
  box-shadow: 0 0 20px var(--primary-color);
  animation: scan 2s infinite linear alternate;
}
@keyframes scan {
  from { top: 0; }
  to   { top: 100%; }
}
.analyzing-status {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
}
.gemini-pulse {
  position: relative;
  width: 60px; height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.pulse-ring {
  position: absolute;
  border-radius: 50%;
  border: 2px solid var(--primary-color);
  animation: pulse-expand 2s ease-out infinite;
  width: 100%; height: 100%;
}
.pulse-ring.delay1 { animation-delay: 0.8s; }
@keyframes pulse-expand {
  0%   { transform: scale(0.6); opacity: 0.8; }
  100% { transform: scale(2);   opacity: 0; }
}
.gemini-logo {
  font-size: 1.8rem;
  color: var(--primary-color);
  animation: spin-slow 4s linear infinite;
}
@keyframes spin-slow {
  from { transform: rotate(0deg); }
  to   { transform: rotate(360deg); }
}
.analyzing-text {
  color: var(--text-secondary);
  font-size: 1rem;
  text-align: center;
  min-height: 1.5em;
  animation: fadeIn 0.4s ease;
}

/* ─── Step 5: Resultado ───────────────────────────────────────────────────── */
.result-step { animation: scaleUp 0.4s ease; }
@keyframes scaleUp {
  from { opacity: 0; transform: scale(0.96); }
  to   { opacity: 1; transform: scale(1); }
}
.result-header {
  display: flex;
  gap: 1.5rem;
  align-items: flex-start;
  margin-bottom: 1.5rem;
}
.result-thumbnail {
  width: 110px;
  height: 110px;
  border-radius: 16px;
  overflow: hidden;
  flex-shrink: 0;
  border: 2px solid rgba(139, 92, 246, 0.4);
}
.result-thumbnail img { width: 100%; height: 100%; object-fit: cover; }
.result-title-area { display: flex; flex-direction: column; gap: 0.5rem; }
.gemini-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: linear-gradient(135deg, rgba(139,92,246,0.2), rgba(110,231,183,0.1));
  border: 1px solid rgba(139,92,246,0.4);
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 0.78rem;
  color: #a78bfa;
  width: fit-content;
}
.food-name {
  font-size: 2rem;
  font-weight: 800;
  color: white;
  margin: 0;
  line-height: 1.2;
}
.portion-tag {
  font-size: 0.85rem;
  color: var(--text-secondary);
  background: rgba(255,255,255,0.06);
  padding: 3px 10px;
  border-radius: 10px;
  width: fit-content;
}

/* ─── Ingredientes ────────────────────────────────────────────────────────── */
.ingredients-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-bottom: 1.5rem;
}
.ingredient-chip {
  background: rgba(110, 231, 183, 0.1);
  border: 1px solid rgba(110, 231, 183, 0.3);
  color: #6ee7b7;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 0.8rem;
}

/* ─── Macros Grid ─────────────────────────────────────────────────────────── */
.macros-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1rem;
  margin-bottom: 1.5rem;
}
.macro-box {
  padding: 1.25rem 0.75rem;
  border-radius: 16px;
  text-align: center;
  border: 1px solid var(--glass-border);
  background: rgba(15, 23, 42, 0.5);
  position: relative;
  overflow: hidden;
}
.macro-box::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 3px;
}
.macro-box.calories::before { background: linear-gradient(90deg, #f59e0b, #ef4444); }
.macro-box.protein::before  { background: linear-gradient(90deg, #6ee7b7, #3b82f6); }
.macro-box.carbs::before    { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
.macro-box.fat::before      { background: linear-gradient(90deg, #ec4899, #a78bfa); }
.macro-val {
  display: block;
  font-size: 1.6rem;
  font-weight: 800;
  color: var(--primary-color);
}
.macro-label { font-size: 0.78rem; color: var(--text-secondary); }

/* ─── Barra de macros ─────────────────────────────────────────────────────── */
.macro-bar-container { margin-bottom: 1.5rem; }
.macro-bar-label { font-size: 0.82rem; color: var(--text-secondary); margin-bottom: 0.5rem; }
.macro-bar {
  height: 10px;
  border-radius: 10px;
  overflow: hidden;
  display: flex;
  background: rgba(255,255,255,0.05);
  margin-bottom: 0.5rem;
}
.bar-segment { height: 100%; transition: width 0.8s ease; }
.bar-protein { background: #6ee7b7; }
.bar-carbs   { background: #fbbf24; }
.bar-fat     { background: #ec4899; }
.bar-legend {
  display: flex;
  gap: 1.25rem;
  font-size: 0.78rem;
  color: var(--text-secondary);
}
.legend-dot {
  display: inline-block;
  width: 8px; height: 8px;
  border-radius: 50%;
  margin-right: 4px;
  vertical-align: middle;
}
.protein-dot { background: #6ee7b7; }
.carbs-dot   { background: #fbbf24; }
.fat-dot     { background: #ec4899; }

/* ─── Recomendaciones ─────────────────────────────────────────────────────── */
.recommendations {
  background: rgba(139, 92, 246, 0.07);
  border: 1px solid rgba(139, 92, 246, 0.25);
  padding: 1.5rem;
  border-radius: 16px;
  margin-bottom: 1.5rem;
}
.recommendations h3 { margin: 0 0 1rem; color: #a78bfa; font-size: 1rem; }
.recommendations ul { list-style: none; padding: 0; margin: 0; }
.recommendations li {
  padding: 0.6rem 0.75rem;
  border-radius: 10px;
  margin-bottom: 0.5rem;
  font-size: 0.95rem;
  line-height: 1.5;
}
.alert-warn { background: rgba(250, 204, 21, 0.08);  color: #fde68a; }
.alert-ok   { background: rgba(52, 211, 153, 0.08);  color: #6ee7b7; }
.alert-tip  { background: rgba(139, 92, 246, 0.08); color: #c4b5fd; }

/* ─── Acciones finales ────────────────────────────────────────────────────── */
.result-actions { display: flex; justify-content: center; }

/* ─── Buttons ─────────────────────────────────────────────────────────────── */
.btn-secondary {
  background: rgba(255,255,255,0.07);
  border: 1px solid rgba(255,255,255,0.15);
  color: white;
  padding: 0.75rem 1.5rem;
  border-radius: 12px;
  cursor: pointer;
  font-family: inherit;
  font-size: 0.95rem;
  transition: all 0.2s;
}
.btn-secondary:hover { background: rgba(255,255,255,0.12); }

/* ─── Food meta ───────────────────────────────────────────────────────────── */
.food-meta { display: flex; gap: 0.5rem; flex-wrap: wrap; align-items: center; }
.cuisine-tag {
  font-size: 0.8rem;
  color: #a78bfa;
  background: rgba(139,92,246,0.12);
  padding: 3px 10px;
  border-radius: 10px;
}

/* ─── Compatibilidad con la dieta ────────────────────────────────────────── */
.compat-card {
  border-radius: 16px;
  padding: 1.25rem 1.5rem;
  margin-bottom: 1.25rem;
  border: 1px solid;
}
.compat-high { background: rgba(52,211,153,0.08);  border-color: rgba(52,211,153,0.3); }
.compat-mid  { background: rgba(251,191,36,0.08);  border-color: rgba(251,191,36,0.3); }
.compat-low  { background: rgba(248,113,113,0.08); border-color: rgba(248,113,113,0.3); }

.compat-header { display: flex; align-items: center; gap: 0.75rem; margin-bottom: 0.5rem; }
.compat-icon   { font-size: 1.5rem; }
.compat-title  { font-size: 0.8rem; color: var(--text-secondary); margin-bottom: 2px; }
.compat-badge  {
  font-size: 0.85rem; font-weight: 700;
  padding: 2px 10px; border-radius: 20px; display: inline-block;
}
.compat-high-badge { background: rgba(52,211,153,0.2);  color: #6ee7b7; }
.compat-mid-badge  { background: rgba(251,191,36,0.2);  color: #fde68a; }
.compat-low-badge  { background: rgba(248,113,113,0.2); color: #fca5a5; }

.compat-reason { font-size: 0.9rem; color: var(--text-secondary); margin: 0 0 0.75rem; }

.daily-pct-row { display: flex; flex-direction: column; gap: 0.35rem; }
.pct-text { font-size: 0.8rem; color: var(--text-secondary); }
.pct-bar-bg {
  height: 8px; border-radius: 8px;
  background: rgba(255,255,255,0.08); overflow: hidden;
}
.pct-bar-fill { height: 100%; border-radius: 8px; transition: width 0.8s ease; }

/* ─── Impacto en el objetivo ─────────────────────────────────────────────── */
.impact-card {
  display: flex;
  gap: 1rem;
  align-items: flex-start;
  padding: 1.25rem 1.5rem;
  background: rgba(139,92,246,0.07);
  border: 1px solid rgba(139,92,246,0.25);
  border-radius: 16px;
  margin-bottom: 1.25rem;
}
.impact-icon  { font-size: 1.75rem; flex-shrink: 0; }
.impact-title { font-size: 0.8rem; color: var(--text-secondary); margin-bottom: 4px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; }
.impact-text  { font-size: 0.95rem; color: white; margin: 0; line-height: 1.6; }

/* ─── Alertas médicas ────────────────────────────────────────────────────── */
.medical-alerts-block {
  background: rgba(239,68,68,0.07);
  border: 1px solid rgba(239,68,68,0.3);
  border-radius: 16px;
  padding: 1.25rem 1.5rem;
  margin-bottom: 1.25rem;
}
.medical-alerts-block h3 { margin: 0 0 0.75rem; color: #fca5a5; font-size: 0.95rem; }
.medical-alert-item {
  font-size: 0.9rem;
  color: #fca5a5;
  background: rgba(239,68,68,0.1);
  padding: 0.6rem 0.9rem;
  border-radius: 10px;
  margin-bottom: 0.5rem;
  line-height: 1.5;
}

/* ─── Sustituciones ──────────────────────────────────────────────────────── */
.substitutions-block {
  background: rgba(110,231,183,0.06);
  border: 1px solid rgba(110,231,183,0.25);
  border-radius: 16px;
  padding: 1.25rem 1.5rem;
  margin-bottom: 1.25rem;
}
.substitutions-block h3 { margin: 0 0 0.35rem; color: #6ee7b7; font-size: 0.95rem; }
.subs-intro { font-size: 0.82rem; color: var(--text-secondary); margin: 0 0 1rem; }
.sub-item {
  background: rgba(255,255,255,0.04);
  border-radius: 12px;
  padding: 0.85rem 1rem;
  margin-bottom: 0.75rem;
  border: 1px solid rgba(255,255,255,0.06);
}
.sub-swap {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: wrap;
  margin-bottom: 0.35rem;
}
.sub-original    { color: #fca5a5; font-weight: 600; text-decoration: line-through; font-size: 0.9rem; }
.sub-arrow       { color: var(--text-secondary); font-size: 1rem; }
.sub-replacement { color: #6ee7b7; font-weight: 700; font-size: 0.9rem; }
.sub-reason      { font-size: 0.82rem; color: var(--text-secondary); margin: 0; line-height: 1.4; }

/* ─── Banner Veredicto Calórico ───────────────────────────────────────────── */
.calorie-verdict-banner {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  padding: 1.25rem 1.5rem;
  border-radius: 18px;
  margin-bottom: 1.5rem;
  border: 2px solid;
  animation: verdictAppear 0.5s cubic-bezier(0.34, 1.56, 0.64, 1);
}
@keyframes verdictAppear {
  from { opacity: 0; transform: scale(0.92) translateY(-8px); }
  to   { opacity: 1; transform: scale(1)    translateY(0); }
}

.verdict-excede {
  background: linear-gradient(135deg, rgba(239,68,68,0.12), rgba(220,38,38,0.06));
  border-color: rgba(239,68,68,0.5);
}
.verdict-ok {
  background: linear-gradient(135deg, rgba(52,211,153,0.12), rgba(16,185,129,0.06));
  border-color: rgba(52,211,153,0.5);
}

.verdict-icon {
  font-size: 2.2rem;
  flex-shrink: 0;
  line-height: 1;
}
.verdict-content { flex: 1; }
.verdict-title {
  font-size: 1rem;
  font-weight: 800;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  margin-bottom: 0.4rem;
}
.verdict-excede .verdict-title { color: #fca5a5; }
.verdict-ok     .verdict-title { color: #6ee7b7; }
.verdict-detail {
  font-size: 0.92rem;
  line-height: 1.6;
  color: rgba(255,255,255,0.85);
}
</style>
