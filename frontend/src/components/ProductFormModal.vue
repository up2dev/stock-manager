<template>
  <div class="modal" @click.self="$emit('close')">
    <div class="modal-content">
      <div class="modal-header">
        <h2>{{ product ? 'Modifier' : 'Nouveau' }} produit</h2>
        <button @click="$emit('close')" class="btn-close">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      <form @submit.prevent="handleSubmit" class="modal-body">
        <div class="form-group">
          <label>Nom du produit *</label>
          <input v-model="formData.nom" type="text" required placeholder="Ex: Lait demi-écrémé" />
        </div>

        <div class="form-group">
          <label>Description</label>
          <textarea v-model="formData.description" placeholder="Description optionnelle..." rows="2"></textarea>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label>Catégorie</label>
            <input v-model="formData.categorie" type="text" list="categories" placeholder="Ex: Produits laitiers" />
            <datalist id="categories">
              <option value="Produits laitiers"></option>
              <option value="Féculents"></option>
              <option value="Conserves"></option>
              <option value="Viande"></option>
              <option value="Poisson"></option>
              <option value="Fruits"></option>
              <option value="Légumes"></option>
              <option value="Boissons"></option>
              <option value="Hygiène"></option>
              <option value="Entretien"></option>
              <option value="Goûter"></option>
              <option value="Petit-déjeuner"></option>
              <option value="Surgelés"></option>
            </datalist>
          </div>

          <div class="form-group">
            <label>Commerce</label>
            <select v-model="formData.commerce_id">
              <option :value="null">Aucun</option>
              <option v-for="commerce in commerceStore.commerces" :key="commerce.id" :value="commerce.id">
                {{ commerce.nom }}
              </option>
            </select>
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label>Quantité actuelle *</label>
            <input v-model.number="formData.quantite_actuelle" type="number" step="0.1" min="0" required />
          </div>

          <div class="form-group">
            <label>Stock minimum *</label>
            <input v-model.number="formData.stock_minimum" type="number" step="0.1" min="0" required />
          </div>

          <div class="form-group">
            <label>Unité</label>
            <input v-model="formData.unite" type="text" list="unites" placeholder="unité" />
            <datalist id="unites">
              <option value="unité"></option>
              <option value="kg"></option>
              <option value="g"></option>
              <option value="L"></option>
              <option value="ml"></option>
              <option value="pack"></option>
              <option value="paquet"></option>
              <option value="boîte"></option>
              <option value="bouteille"></option>
              <option value="pot"></option>
            </datalist>
          </div>
        </div>

        <div class="form-group">
          <label>Prix moyen (€)</label>
          <input v-model.number="formData.prix_moyen" type="number" step="0.01" min="0" placeholder="0.00" />
        </div>

        <div class="form-group">
          <label>Code-barres</label>
          <div class="barcode-input">
            <input v-model="formData.code_barre" type="text" placeholder="Scanner ou saisir le code-barres" />
            <button type="button" @click="showBarcodeScanner = !showBarcodeScanner" class="btn-scan-barcode">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M12 4v1m6 11h2m-6 0h-2v4m0-11v3m0 0h.01M12 12h4.01M16 20h4M4 12h4m12 0h.01M5 8h2a1 1 0 001-1V5a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1zm12 0h2a1 1 0 001-1V5a1 1 0 00-1-1h-2a1 1 0 00-1 1v2a1 1 0 001 1zM5 20h2a1 1 0 001-1v-2a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1z" />
              </svg>
              Scanner
            </button>
          </div>
        </div>

        <div v-if="showBarcodeScanner" class="barcode-scanner-section">
          <BarcodeScanner @scanned="handleBarcodeScanned" @error="handleScanError" />
        </div>

        <!-- ═══════════════════════════════════════ -->
        <!-- IMAGE DU PRODUIT                        -->
        <!-- ═══════════════════════════════════════ -->
        <div class="form-group">
          <label>Image du produit</label>

          <!-- Aperçu image existante -->
          <div v-if="imagePreview || (product?.image_path && !imageHasToRemove)" class="image-preview-wrapper">
            <div class="image-preview">
              <img :src="imagePreview || product.image_path" alt="Aperçu" />
              <button type="button" @click="removeImage" class="btn-remove-image">
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>

          <!-- Boutons selon l'appareil -->
          <div v-else-if="!showCamera" class="image-actions">
            <!-- Toujours : choisir depuis fichier/galerie -->
            <label class="upload-label">
              <input type="file" accept="image/*" @change="handleImageSelect" hidden />
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
              <span>{{ isMobile ? 'Galerie' : 'Choisir une image' }}</span>
            </label>

            <!-- Mobile + caméra : ouvre l'app photo native -->
            <label v-if="isMobile && hasCamera" class="btn-capture-native">
              <input type="file" accept="image/*" capture="environment" @change="handleImageSelect" hidden />
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z" />
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M15 13a3 3 0 11-6 0 3 3 0 016 0z" />
              </svg>
              <span>Prendre une photo</span>
            </label>

            <!-- PC + webcam : flux vidéo in-app -->
            <button v-if="!isMobile && hasCamera" type="button" @click="openCamera" class="btn-take-photo">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z" />
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M15 13a3 3 0 11-6 0 3 3 0 016 0z" />
              </svg>
              <span>Webcam</span>
            </button>
          </div>

          <!-- ═══════════════════════════════ -->
          <!-- CAMÉRA EN DIRECT (PC)           -->
          <!-- ═══════════════════════════════ -->
          <div v-if="showCamera" class="camera-section">
            <div class="camera-container">
              <video ref="videoElement" autoplay playsinline muted class="camera-video"></video>
              <canvas ref="canvasElement" class="camera-canvas"></canvas>
              <div v-if="flashActive" class="camera-flash"></div>
            </div>

            <div class="camera-controls">
              <button v-if="hasMultipleCameras" type="button" @click="switchCamera" class="btn-camera-switch">
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
              </button>

              <button type="button" @click="capturePhoto" class="btn-capture">
                <div class="capture-circle"></div>
              </button>

              <button type="button" @click="closeCamera" class="btn-camera-close">
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>
        </div>

        <div class="form-actions">
          <button type="button" @click="$emit('close')" class="btn-cancel">
            Annuler
          </button>
          <button type="submit" class="btn-submit" :disabled="loading">
            {{ loading ? 'Enregistrement...' : (product ? 'Mettre à jour' : 'Créer') }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, nextTick } from 'vue'
import { useProductStore } from '../stores/products'
import { useCommerceStore } from '../stores/commerces'
import BarcodeScanner from './BarcodeScanner.vue'

const props = defineProps({
  product: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['close', 'submit'])

const productStore = useProductStore()
const commerceStore = useCommerceStore()

const formData = reactive({
  nom: '',
  description: '',
  categorie: '',
  commerce_id: null,
  quantite_actuelle: 0,
  stock_minimum: 1,
  unite: 'unité',
  prix_moyen: null,
  code_barre: ''
})

const imageFile = ref(null)
const imagePreview = ref(null)
const showBarcodeScanner = ref(false)
const loading = ref(false)
const imageHasToRemove = ref(false)

// ─── Détection appareil ───
const isMobile = ref(false)
const hasCamera = ref(false)

// ─── Caméra photo (PC) ───
const showCamera = ref(false)
const videoElement = ref(null)
const canvasElement = ref(null)
const flashActive = ref(false)
const hasMultipleCameras = ref(false)
let currentStream = null
let useFrontCamera = false

// ─── Détection des capacités ───
const detectCapabilities = async () => {
  // Mobile ?
  isMobile.value = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i
    .test(navigator.userAgent)
    || ('ontouchstart' in window && window.innerWidth < 1024)

  // Caméra disponible ?
  try {
    if (!navigator.mediaDevices?.enumerateDevices) {
      hasCamera.value = false
      return
    }
    const devices = await navigator.mediaDevices.enumerateDevices()
    hasCamera.value = devices.some(d => d.kind === 'videoinput')
  } catch (e) {
    hasCamera.value = isMobile.value
  }

  console.log(`📱 Mobile: ${isMobile.value} | 📷 Caméra: ${hasCamera.value}`)
}

// ─── Ouvrir la caméra (PC) ───
const openCamera = async () => {
  try {
    showCamera.value = true
    await nextTick()

    const devices = await navigator.mediaDevices.enumerateDevices()
    const cameras = devices.filter(d => d.kind === 'videoinput')
    hasMultipleCameras.value = cameras.length > 1

    await startCameraStream()
  } catch (err) {
    console.error('❌ Erreur ouverture caméra:', err)

    if (err.name === 'NotAllowedError') {
      alert('Accès caméra refusé. Autorisez la caméra dans les paramètres.')
    } else {
      alert('Impossible d\'accéder à la caméra: ' + err.message)
    }

    showCamera.value = false
  }
}

// ─── Démarrer le flux vidéo ───
const startCameraStream = async () => {
  stopCameraStream()

  const constraints = {
    video: {
      facingMode: useFrontCamera ? 'user' : 'environment',
      width: { ideal: 1280 },
      height: { ideal: 960 },
    },
    audio: false,
  }

  try {
    currentStream = await navigator.mediaDevices.getUserMedia(constraints)
  } catch (e) {
    console.warn('⚠️ Fallback caméra sans facingMode')
    currentStream = await navigator.mediaDevices.getUserMedia({
      video: true,
      audio: false,
    })
  }

  if (videoElement.value) {
    videoElement.value.srcObject = currentStream
    await videoElement.value.play()
    console.log(`📷 Caméra: ${videoElement.value.videoWidth}x${videoElement.value.videoHeight}`)
  }
}

// ─── Basculer caméra ───
const switchCamera = async () => {
  useFrontCamera = !useFrontCamera
  await startCameraStream()
}

// ─── Capturer la photo ───
const capturePhoto = () => {
  if (!videoElement.value || !canvasElement.value) return

  const video = videoElement.value
  const canvas = canvasElement.value
  const ctx = canvas.getContext('2d')

  canvas.width = video.videoWidth
  canvas.height = video.videoHeight

  if (useFrontCamera) {
    ctx.translate(canvas.width, 0)
    ctx.scale(-1, 1)
  }

  ctx.drawImage(video, 0, 0, canvas.width, canvas.height)

  // Flash
  flashActive.value = true
  setTimeout(() => { flashActive.value = false }, 200)

  // Vibrer
  if (navigator.vibrate) {
    navigator.vibrate(100)
  }

  // Convertir en fichier
  canvas.toBlob(
    (blob) => {
      if (!blob) return

      const fileName = `photo_${Date.now()}.jpg`
      const file = new File([blob], fileName, { type: 'image/jpeg' })

      imageFile.value = file

      const reader = new FileReader()
      reader.onload = (e) => {
        imagePreview.value = e.target.result
      }
      reader.readAsDataURL(blob)

      console.log(`📸 Photo: ${fileName} (${(blob.size / 1024).toFixed(0)} Ko)`)

      closeCamera()
    },
    'image/jpeg',
    0.85
  )
}

// ─── Arrêter le flux ───
const stopCameraStream = () => {
  if (currentStream) {
    currentStream.getTracks().forEach(track => track.stop())
    currentStream = null
  }
}

// ─── Fermer la caméra ───
const closeCamera = () => {
  stopCameraStream()
  showCamera.value = false
}

// ─── Sélection image fichier ───
const handleImageSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    imageFile.value = file
    const reader = new FileReader()
    reader.onload = (e) => {
      imagePreview.value = e.target.result
    }
    reader.readAsDataURL(file)
  }
}

// ─── Supprimer image ───
const removeImage = () => {
  imageFile.value = null
  imagePreview.value = null
  imageHasToRemove.value = true
}

// ─── Code-barres ───
const handleBarcodeScanned = (scanResult) => {
  formData.code_barre = scanResult.code
  showBarcodeScanner.value = false
}

const handleScanError = (error) => {
  alert('Erreur lors du scan: ' + error)
}

// ─── Soumission formulaire ───
const handleSubmit = async () => {
  loading.value = true
  try {
    let savedProduct

    if (props.product) {
      savedProduct = await productStore.updateProduit(props.product.id, formData)
    } else {
      savedProduct = await productStore.createProduit(formData)
    }

    if (imageFile.value && savedProduct) {
      await productStore.uploadImage(savedProduct.id, imageFile.value)
    }

    if (imageHasToRemove.value) {
      await productStore.deleteImage(savedProduct.id)
    }

    emit('submit')
    emit('close')
  } catch (error) {
    console.error('Erreur:', error)
    alert('Erreur lors de l\'enregistrement du produit')
  } finally {
    loading.value = false
  }
}

// ─── Lifecycle ───
onMounted(async () => {
  commerceStore.fetchCommerces()
  await detectCapabilities()

  if (props.product) {
    Object.assign(formData, {
      nom: props.product.nom,
      description: props.product.description || '',
      categorie: props.product.categorie || '',
      commerce_id: props.product.commerce_id,
      quantite_actuelle: props.product.quantite_actuelle,
      stock_minimum: props.product.stock_minimum,
      unite: props.product.unite,
      prix_moyen: props.product.prix_moyen,
      code_barre: props.product.code_barre || ''
    })
  }
})

onUnmounted(() => {
  stopCameraStream()
})
</script>

<style scoped>
.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
  overflow-y: auto;
}

.modal-content {
  background: white;
  border-radius: 16px;
  max-width: 600px;
  width: 100%;
  max-height: 90vh;
  display: flex;
  flex-direction: column;
}

.modal-header {
  padding: 24px;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-shrink: 0;
}

.modal-header h2 {
  margin: 0;
  font-size: 24px;
  color: #111827;
}

.btn-close {
  width: 32px;
  height: 32px;
  border: none;
  background: #f3f4f6;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s;
}

.btn-close:hover {
  background: #e5e7eb;
}

.btn-close svg {
  width: 20px;
  height: 20px;
  color: #6b7280;
}

.modal-body {
  padding: 24px;
  overflow-y: auto;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
  color: #374151;
  font-size: 14px;
}

.form-group input[type="text"],
.form-group input[type="number"],
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 12px;
  border: 2px solid #e5e7eb;
  border-radius: 8px;
  font-size: 16px;
  transition: border-color 0.2s;
  box-sizing: border-box;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #3b82f6;
}

.form-group textarea {
  resize: vertical;
  font-family: inherit;
}

.form-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 16px;
  margin-bottom: 20px;
}

/* ─── Code-barres ─── */
.barcode-input {
  display: flex;
  gap: 8px;
}

.barcode-input input {
  flex: 1;
}

.btn-scan-barcode {
  background: #3b82f6;
  color: white;
  border: none;
  padding: 0 16px;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  white-space: nowrap;
  transition: background 0.2s;
}

.btn-scan-barcode:hover {
  background: #2563eb;
}

.btn-scan-barcode svg {
  width: 18px;
  height: 18px;
}

.barcode-scanner-section {
  margin-top: 16px;
  padding: 16px;
  background: #f9fafb;
  border-radius: 8px;
}

/* ═══════════════════════════════ */
/* IMAGE : boutons d'action       */
/* ═══════════════════════════════ */
.image-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.upload-label,
.btn-take-photo,
.btn-capture-native {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 140px;
  height: 140px;
  border: 2px dashed #d1d5db;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
  background: white;
  color: #6b7280;
  font-size: 13px;
  gap: 8px;
}

.upload-label:hover,
.btn-take-photo:hover,
.btn-capture-native:hover {
  border-color: #3b82f6;
  background: #eff6ff;
  color: #3b82f6;
}

.upload-label svg,
.btn-take-photo svg,
.btn-capture-native svg {
  width: 36px;
  height: 36px;
  color: #9ca3af;
  transition: color 0.2s;
}

.upload-label:hover svg,
.btn-take-photo:hover svg,
.btn-capture-native:hover svg {
  color: #3b82f6;
}

.btn-take-photo {
  border-color: #a7f3d0;
  background: #ecfdf5;
}

.btn-take-photo:hover {
  border-color: #22c55e;
  background: #dcfce7;
}

.btn-take-photo svg {
  color: #22c55e;
}

.btn-capture-native {
  border-color: #fde68a;
  background: #fffbeb;
}

.btn-capture-native:hover {
  border-color: #f59e0b;
  background: #fef3c7;
}

.btn-capture-native svg {
  color: #f59e0b;
}

/* ═══════════════════════════════ */
/* APERÇU IMAGE                   */
/* ═══════════════════════════════ */
.image-preview-wrapper {
  margin-top: 8px;
}

.image-preview {
  position: relative;
  width: 200px;
  height: 200px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.image-preview img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.btn-remove-image {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 32px;
  height: 32px;
  background: rgba(0, 0, 0, 0.7);
  border: none;
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s;
}

.btn-remove-image:hover {
  background: rgba(0, 0, 0, 0.9);
}

.btn-remove-image svg {
  width: 18px;
  height: 18px;
  color: white;
}

/* ═══════════════════════════════════ */
/* CAMÉRA EN DIRECT (PC)              */
/* ═══════════════════════════════════ */
.camera-section {
  margin-top: 12px;
  border-radius: 12px;
  overflow: hidden;
  background: #000;
}

.camera-container {
  position: relative;
  width: 100%;
  aspect-ratio: 4/3;
  overflow: hidden;
}

.camera-video {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.camera-canvas {
  display: none;
}

.camera-flash {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: white;
  animation: flash 0.2s ease-out forwards;
  z-index: 20;
}

@keyframes flash {
  0% {
    opacity: 0.9;
  }

  100% {
    opacity: 0;
  }
}

.camera-controls {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 24px;
  padding: 16px;
  background: #111;
}

.btn-camera-switch,
.btn-camera-close {
  width: 44px;
  height: 44px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  background: rgba(255, 255, 255, 0.1);
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.btn-camera-switch:hover,
.btn-camera-close:hover {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.5);
}

.btn-camera-switch svg,
.btn-camera-close svg {
  width: 22px;
  height: 22px;
  color: white;
}

.btn-capture {
  width: 68px;
  height: 68px;
  border: 4px solid white;
  background: transparent;
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.15s;
  padding: 4px;
}

.btn-capture:hover {
  transform: scale(1.05);
}

.btn-capture:active {
  transform: scale(0.95);
}

.capture-circle {
  width: 100%;
  height: 100%;
  background: white;
  border-radius: 50%;
  transition: background 0.15s;
}

.btn-capture:active .capture-circle {
  background: #e5e7eb;
}

/* ─── Actions formulaire ─── */
.form-actions {
  display: flex;
  gap: 12px;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #e5e7eb;
}

.btn-cancel,
.btn-submit {
  flex: 1;
  padding: 12px;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-cancel {
  background: #e5e7eb;
  color: #374151;
}

.btn-cancel:hover {
  background: #d1d5db;
}

.btn-submit {
  background: #3b82f6;
  color: white;
}

.btn-submit:hover:not(:disabled) {
  background: #2563eb;
}

.btn-submit:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* ─── Responsive ─── */
@media (max-width: 640px) {
  .modal {
    padding: 0;
  }

  .modal-content {
    max-height: 100vh;
    border-radius: 0;
  }

  .form-row {
    grid-template-columns: 1fr;
  }

  .image-actions {
    justify-content: center;
  }

  .upload-label,
  .btn-take-photo,
  .btn-capture-native {
    width: 110px;
    height: 110px;
    font-size: 11px;
  }

  .upload-label svg,
  .btn-take-photo svg,
  .btn-capture-native svg {
    width: 28px;
    height: 28px;
  }
}
</style>