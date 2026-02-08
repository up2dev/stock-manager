// composables/useBarcodeScanner.js
import { ref, onUnmounted } from 'vue'
import Quagga from '@ericblade/quagga2'

export function useBarcodeScanner() {
  const isScanning = ref(false)
  const error = ref(null)
  const lastScannedCode = ref(null)

  let scanTimeout = null
  let lastDetectedCode = null
  let detectionCount = 0

  // ─── Démarrage ───
  const startScanning = async (elementId, onSuccess, onError) => {
    if (isScanning.value) return

    try {
      error.value = null
      lastScannedCode.value = null
      lastDetectedCode = null
      detectionCount = 0

      await new Promise(resolve => setTimeout(resolve, 200))

      const element = document.getElementById(elementId)
      if (!element) throw new Error(`Élément #${elementId} introuvable`)

      element.innerHTML = ''

      // Demander la permission caméra
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true })
        stream.getTracks().forEach(t => t.stop())
      } catch (e) {
        if (e.name === 'NotAllowedError') {
          throw new Error('Accès caméra refusé. Autorisez la caméra dans les paramètres.')
        }
        throw e
      }

      await new Promise((resolve, reject) => {
        Quagga.init(
          {
            inputStream: {
              name: 'Live',
              type: 'LiveStream',
              target: element,
              constraints: {
                // Demander la meilleure résolution possible
                width: { min: 640, ideal: 1280, max: 1920 },
                height: { min: 480, ideal: 720, max: 1080 },
                facingMode: 'environment',
                // Forcer l'autofocus si disponible
                focusMode: 'continuous',
              },
            },
            locator: {
              patchSize: 'medium',
              halfSample: true,
            },
            numOfWorkers: navigator.hardwareConcurrency || 4,
            frequency: 20,
            decoder: {
              readers: [
                'ean_reader',
                'ean_8_reader',
                'upc_reader',
                'upc_e_reader',
                'code_128_reader',
                'code_39_reader',
                'code_93_reader',
                'codabar_reader',
                'i2of5_reader',
              ],
              multiple: false,
            },
            locate: true,
          },
          (err) => {
            if (err) {
              console.error('❌ Quagga init error:', err)
              reject(new Error(humanizeError(err)))
              return
            }

            console.log('✅ Quagga initialisé')

            // Vérifier la vidéo
            const video = element.querySelector('video')
            if (video) {
              video.setAttribute('playsinline', 'true')
              video.setAttribute('autoplay', 'true')
              video.style.width = '100%'
              video.style.height = '100%'
              video.style.objectFit = 'cover'
              video.style.borderRadius = '12px'

              video.addEventListener('loadeddata', () => {
                console.log(`🎥 Vidéo: ${video.videoWidth}x${video.videoHeight}`)
              })
            }

            // Masquer le canvas de debug de Quagga
            const canvases = element.querySelectorAll('canvas')
            canvases.forEach(c => {
              c.style.display = 'none'
            })

            resolve()
          }
        )
      })

      // ─── Détection avec validation anti-faux-positifs ───
      Quagga.onDetected((result) => {
        const code = result.codeResult.code
        const format = result.codeResult.format

        if (!code) return

        // ─── Validation : le même code doit être lu 3 fois ───
        if (lastDetectedCode === code) {
          detectionCount++
        } else {
          lastDetectedCode = code
          detectionCount = 1
        }

        console.log(`🔍 Détection brute [${format}]: ${code} (${detectionCount}/3)`)

        // Confirmer seulement après 3 lectures identiques
        if (detectionCount >= 3) {
          console.log(`✅✅✅ CODE CONFIRMÉ [${format}]: ${code}`)

          // Debounce
          if (lastScannedCode.value === code && scanTimeout) return

          lastScannedCode.value = code

          clearTimeout(scanTimeout)
          scanTimeout = setTimeout(() => {
            lastScannedCode.value = null
            scanTimeout = null
          }, 3000)

          // Vibrer si possible (mobile)
          if (navigator.vibrate) {
            navigator.vibrate(200)
          }

          onSuccess(code, {
            result: {
              format: { formatName: format },
            },
          })
        }
      })

      // Log frames traitées
      let frameCount = 0
      Quagga.onProcessed((result) => {
        frameCount++
        if (frameCount % 200 === 0) {
          console.log(`🔄 ${frameCount} frames analysées`)
        }
      })

      Quagga.start()
      isScanning.value = true

      console.log('✅ Scanner Quagga démarré')
      console.log('🔍 Présentez un code-barres devant la caméra')

    } catch (err) {
      error.value = err.message || 'Erreur inconnue'
      console.error('❌ Erreur:', err)
      if (onError) onError(error.value)
      await cleanup()
      throw err
    }
  }

  const humanizeError = (err) => {
    const msg = typeof err === 'string' ? err : err.message || ''
    if (msg.includes('NotAllowedError') || msg.includes('Permission')) {
      return 'Accès caméra refusé.'
    }
    if (msg.includes('NotFoundError')) {
      return 'Aucune caméra détectée.'
    }
    if (msg.includes('NotReadableError') || msg.includes('Could not start')) {
      return 'Caméra utilisée par une autre application.'
    }
    if (msg.includes('OverconstrainedError')) {
      return 'Configuration caméra non supportée.'
    }
    return msg
  }

  const cleanup = async () => {
    try {
      Quagga.offDetected()
      Quagga.offProcessed()
      Quagga.stop()
    } catch (e) {
      // Ignorer
    }
    clearTimeout(scanTimeout)
    scanTimeout = null
    lastDetectedCode = null
    detectionCount = 0
    isScanning.value = false
  }

  const stopScanning = async () => {
    console.log('🛑 Arrêt...')
    await cleanup()
    console.log('🛑 Arrêté')
  }

  const pauseScanning = () => {
    try { Quagga.pause() } catch (e) { /* */ }
  }

  const resumeScanning = () => {
    try { Quagga.start() } catch (e) { /* */ }
  }

  const getCameras = async () => {
    const devices = await navigator.mediaDevices.enumerateDevices()
    return devices
      .filter(d => d.kind === 'videoinput')
      .map(d => ({ id: d.deviceId, label: d.label }))
  }

  onUnmounted(() => cleanup())

  return {
    isScanning,
    error,
    lastScannedCode,
    startScanning,
    stopScanning,
    pauseScanning,
    resumeScanning,
    getCameras,
  }
}