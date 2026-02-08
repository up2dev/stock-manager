<!-- components/BarcodeScanner.vue -->
<template>
  <div class="barcode-scanner">
    <!-- État : prêt -->
    <div v-if="!showViewport" class="scanner-start">
      <button @click="start" class="btn-scan" :disabled="loading">
        <svg v-if="!loading" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v1m6 11h2m-6 0h-2v4m0-11v3m0 0h.01M12
               12h4.01M16 20h4M4 12h4m12 0h.01M5 8h2a1 1
               0 001-1V5a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1
               1 0 001 1zm12 0h2a1 1 0 001-1V5a1 1 0
               00-1-1h-2a1 1 0 00-1 1v2a1 1 0 001 1zM5
               20h2a1 1 0 001-1v-2a1 1 0 00-1-1H5a1 1 0
               00-1 1v2a1 1 0 001 1z" />
        </svg>
        <svg v-else class="spinner" viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" opacity="0.25" />
          <path fill="currentColor" opacity="0.75" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
        </svg>
        {{ loading ? 'Démarrage caméra...' : 'Scanner un code-barres' }}
      </button>
      <p class="scanner-info">
        Positionnez le code-barres bien centré devant la caméra
      </p>
    </div>

    <!-- État : scan actif -->
    <div v-else class="scanner-active">
      <div class="scanner-container">
        <div id="reader" class="scanner-viewport"></div>

        <!-- Guide visuel superposé -->
        <div v-if="isScanning" class="scanner-overlay">
          <div class="scan-line"></div>
          <p class="scan-hint">
            Alignez le code-barres dans le cadre rouge
          </p>
        </div>
      </div>

      <!-- Debug info (retirer en prod) -->
      <div v-if="debugInfo" class="debug-panel">
        <small>{{ debugInfo }}</small>
      </div>

      <button @click="stop" class="btn-stop">
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
        </svg>
        Arrêter le scan
      </button>
    </div>

    <!-- Résultat -->
    <div v-if="scannedCode" class="scan-result">
      <span class="result-icon">✅</span>
      <div class="result-content">
        <span class="result-label">Code détecté</span>
        <code class="result-code">{{ scannedCode }}</code>
      </div>
    </div>

    <!-- Erreur -->
    <div v-if="error" class="scanner-error">
      <span>⚠️</span>
      <div>
        <p class="error-message">{{ error }}</p>
        <button @click="retryStart" class="error-retry">Réessayer</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onUnmounted } from 'vue'
import { useBarcodeScanner } from '../composables/useBarcodeScanner'

const emit = defineEmits(['scanned', 'error'])

const {
  isScanning,
  error: scanError,
  startScanning,
  stopScanning,
} = useBarcodeScanner()

const error = ref(null)
const loading = ref(false)
const showViewport = ref(false)
const scannedCode = ref(null)
const debugInfo = ref('')

const start = async () => {
  if (loading.value || isScanning.value) return

  loading.value = true
  error.value = null
  scannedCode.value = null
  debugInfo.value = ''

  try {
    // 1. Monter le div#reader
    showViewport.value = true

    // 2. Attendre le rendu DOM
    await nextTick()
    await new Promise(resolve => setTimeout(resolve, 300))

    // 3. Vérifier
    const el = document.getElementById('reader')
    if (!el) {
      throw new Error('Élément #reader introuvable')
    }

    console.log('📐 Élément reader trouvé:', el.offsetWidth, 'x', el.offsetHeight)

    // 4. Démarrer le scan
    await startScanning(
      'reader',
      (decodedText, decodedResult) => {
        const format = decodedResult?.result?.format?.formatName || 'inconnu'
        scannedCode.value = decodedText
        debugInfo.value = `Format: ${format}`

        emit('scanned', {
          code: decodedText,
          format: format,
        })

        // Arrêter après scan réussi
        stop()
      },
      (errMsg) => {
        // Erreurs non critiques, on les ignore
      }
    )
  } catch (err) {
    error.value = err.message || 'Erreur inconnue'
    emit('error', error.value)
    showViewport.value = false
  } finally {
    loading.value = false
  }
}

const stop = async () => {
  try {
    await stopScanning()
  } catch (err) {
    console.warn('Erreur arrêt:', err)
  } finally {
    showViewport.value = false
  }
}

const retryStart = () => {
  error.value = null
  start()
}

onUnmounted(() => {
  showViewport.value = false
  loading.value = false
})
</script>

<style scoped>
.barcode-scanner {
  width: 100%;
  max-width: 500px;
  margin: 0 auto;
}

.scanner-start {
  text-align: center;
  padding: 32px 16px;
}

.btn-scan {
  background: #3b82f6;
  color: white;
  border: none;
  padding: 16px 32px;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  transition: all 0.2s;
}

.btn-scan:hover:not(:disabled) {
  background: #2563eb;
}

.btn-scan:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.btn-scan svg {
  width: 24px;
  height: 24px;
}

.scanner-info {
  margin-top: 12px;
  color: #6b7280;
  font-size: 14px;
}

.spinner {
  width: 24px;
  height: 24px;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* ─── Zone vidéo ─── */
.scanner-active {
  position: relative;
}

.scanner-container {
  position: relative;
  width: 100%;
  border-radius: 12px;
  overflow: hidden;
  background: #000;
  /* IMPORTANT : hauteur minimale pour que la vidéo s'affiche */
  min-height: 350px;
}

.scanner-viewport {
  width: 100%;
  min-height: 350px;
}

/* Forcer html5-qrcode à utiliser tout l'espace */
.scanner-viewport :deep(video) {
  object-fit: cover !important;
  width: 100% !important;
  min-height: 350px !important;
}

.scanner-viewport :deep(#reader__scan_region) {
  min-height: 300px !important;
}

.scanner-viewport :deep(#reader__dashboard) {
  display: none !important;
}

/* ─── Ligne de scan animée ─── */
.scanner-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 10;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  align-items: center;
}

.scan-line {
  position: absolute;
  left: 10%;
  right: 10%;
  height: 2px;
  background: #ef4444;
  box-shadow: 0 0 8px rgba(239, 68, 68, 0.6);
  animation: scan-sweep 2s ease-in-out infinite;
}

@keyframes scan-sweep {

  0%,
  100% {
    top: 30%;
  }

  50% {
    top: 70%;
  }
}

.scan-hint {
  color: #fff;
  font-size: 13px;
  text-align: center;
  padding: 12px;
  margin: 0;
  background: linear-gradient(transparent, rgba(0, 0, 0, 0.7));
  width: 100%;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.8);
}

/* ─── Debug (retirer en prod) ─── */
.debug-panel {
  padding: 8px 12px;
  background: #f3f4f6;
  border-radius: 6px;
  margin-top: 8px;
  color: #6b7280;
  font-family: monospace;
}

/* ─── Bouton arrêt ─── */
.btn-stop {
  margin-top: 12px;
  width: 100%;
  background: #ef4444;
  color: white;
  border: none;
  padding: 14px;
  border-radius: 10px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.btn-stop:hover {
  background: #dc2626;
}

.btn-stop svg {
  width: 20px;
  height: 20px;
}

/* ─── Résultat ─── */
.scan-result {
  margin-top: 16px;
  padding: 16px;
  background: #ecfdf5;
  border: 1px solid #a7f3d0;
  border-radius: 10px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.result-icon {
  font-size: 24px;
}

.result-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.result-label {
  font-size: 12px;
  font-weight: 600;
  color: #065f46;
  text-transform: uppercase;
}

.result-code {
  font-size: 20px;
  font-weight: 700;
  color: #047857;
  font-family: monospace;
}

/* ─── Erreur ─── */
.scanner-error {
  margin-top: 16px;
  padding: 14px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 10px;
  display: flex;
  gap: 10px;
}

.error-message {
  margin: 0 0 8px 0;
  color: #991b1b;
  font-size: 14px;
}

.error-retry {
  background: #fee2e2;
  border: 1px solid #fca5a5;
  color: #b91c1c;
  padding: 6px 16px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
}

.error-retry:hover {
  background: #fecaca;
}
</style>