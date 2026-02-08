<template>
  <div class="modal" @click.self="$emit('close')">
    <div class="modal-content">
      <div class="modal-header">
        <h2>{{ type === 'add' ? 'Ajouter du stock' : 'Utiliser du stock' }}</h2>
        <button @click="$emit('close')" class="btn-close">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      <div class="modal-body">
        <div class="product-info">
          <div v-if="product.image_path" class="product-image">
            <img :src="product.image_path" :alt="product.nom" />
          </div>
          <div class="product-details">
            <h3>{{ product.nom }}</h3>
            <div class="stock-status">
              <span>Stock actuel:</span>
              <strong :class="stockClass">{{ product.quantite_actuelle }} {{ product.unite }}</strong>
            </div>
            <div class="stock-min">
              Stock minimum: {{ product.stock_minimum }} {{ product.unite }}
            </div>
          </div>
        </div>

        <form @submit.prevent="handleSubmit">
          <div class="form-group">
            <label>Quantité {{ type === 'add' ? 'à ajouter' : 'utilisée' }}</label>
            <div class="quantity-input">
              <button type="button" @click="decrementQuantity" class="btn-qty">
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 12H4" />
                </svg>
              </button>
              <input 
                v-model.number="quantite" 
                type="number" 
                step="0.1"
                min="0.1"
                required
              />
              <button type="button" @click="incrementQuantity" class="btn-qty">
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
                </svg>
              </button>
              <span class="unite">{{ product.unite }}</span>
            </div>
          </div>

          <div class="quick-buttons">
            <button 
              v-for="quick in quickAmounts" 
              :key="quick"
              type="button"
              @click="quantite = quick"
              class="btn-quick"
            >
              {{ quick }}
            </button>
          </div>

          <div class="form-group">
            <label>Commentaire (optionnel)</label>
            <textarea 
              v-model="commentaire" 
              rows="2"
              placeholder="Ex: Courses du 06/02/2024"
            ></textarea>
          </div>

          <div v-if="type === 'add'" class="stock-preview success">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <div>
              <div>Nouveau stock: <strong>{{ newStock }} {{ product.unite }}</strong></div>
              <div class="hint">{{ newStock >= product.stock_minimum ? '✓ Stock suffisant' : '⚠ Toujours en dessous du minimum' }}</div>
            </div>
          </div>

          <div v-else class="stock-preview warning">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
            <div>
              <div>Stock restant: <strong>{{ newStock }} {{ product.unite }}</strong></div>
              <div class="hint" v-if="newStock < product.stock_minimum">⚠ Sera ajouté à la liste de courses</div>
              <div class="hint" v-else-if="newStock < 0">❌ Stock insuffisant!</div>
            </div>
          </div>

          <div class="form-actions">
            <button type="button" @click="$emit('close')" class="btn-cancel">
              Annuler
            </button>
            <button 
              type="submit" 
              class="btn-submit" 
              :class="type === 'add' ? 'btn-add' : 'btn-use'"
              :disabled="newStock < 0"
            >
              {{ type === 'add' ? 'Ajouter' : 'Utiliser' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  product: {
    type: Object,
    required: true
  },
  type: {
    type: String,
    required: true,
    validator: (value) => ['add', 'use'].includes(value)
  }
})

const emit = defineEmits(['close', 'submit'])

const quantite = ref(1)
const commentaire = ref('')

const quickAmounts = computed(() => {
  if (props.type === 'add') {
    return [1, 2, 5, 10]
  } else {
    return [1, 2, 3, 5]
  }
})

const newStock = computed(() => {
  if (props.type === 'add') {
    return props.product.quantite_actuelle + quantite.value
  } else {
    return props.product.quantite_actuelle - quantite.value
  }
})

const stockClass = computed(() => {
  const current = props.product.quantite_actuelle
  const min = props.product.stock_minimum
  if (current === 0) return 'zero'
  if (current < min) return 'low'
  return 'ok'
})

const incrementQuantity = () => {
  quantite.value += 1
}

const decrementQuantity = () => {
  if (quantite.value > 0.1) {
    quantite.value = Math.max(0.1, quantite.value - 1)
  }
}

const handleSubmit = () => {
  if (newStock.value < 0) {
    alert('Stock insuffisant!')
    return
  }
  
  emit('submit', {
    quantite: quantite.value,
    commentaire: commentaire.value || null
  })
}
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
}

.modal-content {
  background: white;
  border-radius: 16px;
  max-width: 500px;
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
}

.modal-header h2 {
  margin: 0;
  font-size: 20px;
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

.product-info {
  display: flex;
  gap: 16px;
  padding: 16px;
  background: #f9fafb;
  border-radius: 12px;
  margin-bottom: 24px;
}

.product-image {
  width: 80px;
  height: 80px;
  flex-shrink: 0;
  border-radius: 8px;
  overflow: hidden;
}

.product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-details {
  flex: 1;
}

.product-details h3 {
  margin: 0 0 8px;
  font-size: 18px;
  color: #111827;
}

.stock-status {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.stock-status span {
  font-size: 14px;
  color: #6b7280;
}

.stock-status strong {
  font-size: 16px;
}

.stock-status strong.ok {
  color: #10b981;
}

.stock-status strong.low {
  color: #f59e0b;
}

.stock-status strong.zero {
  color: #ef4444;
}

.stock-min {
  font-size: 13px;
  color: #9ca3af;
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

.quantity-input {
  display: flex;
  align-items: center;
  gap: 8px;
}

.quantity-input input {
  flex: 1;
  padding: 12px;
  border: 2px solid #e5e7eb;
  border-radius: 8px;
  font-size: 18px;
  text-align: center;
  font-weight: 600;
}

.quantity-input input:focus {
  outline: none;
  border-color: #3b82f6;
}

.btn-qty {
  width: 48px;
  height: 48px;
  border: 2px solid #e5e7eb;
  background: white;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.btn-qty:hover {
  background: #f3f4f6;
  border-color: #3b82f6;
}

.btn-qty svg {
  width: 20px;
  height: 20px;
  color: #374151;
}

.unite {
  font-size: 14px;
  color: #6b7280;
  font-weight: 600;
  min-width: 40px;
}

.quick-buttons {
  display: flex;
  gap: 8px;
  margin-bottom: 20px;
}

.btn-quick {
  flex: 1;
  padding: 8px;
  border: 2px solid #e5e7eb;
  background: white;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-quick:hover {
  background: #f3f4f6;
  border-color: #3b82f6;
}

textarea {
  width: 100%;
  padding: 12px;
  border: 2px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;
  font-family: inherit;
  resize: vertical;
}

textarea:focus {
  outline: none;
  border-color: #3b82f6;
}

.stock-preview {
  padding: 16px;
  border-radius: 12px;
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.stock-preview.success {
  background: #d1fae5;
  color: #065f46;
}

.stock-preview.warning {
  background: #fef3c7;
  color: #92400e;
}

.stock-preview svg {
  width: 24px;
  height: 24px;
  flex-shrink: 0;
}

.stock-preview strong {
  font-size: 16px;
}

.hint {
  font-size: 13px;
  margin-top: 4px;
  opacity: 0.8;
}

.form-actions {
  display: flex;
  gap: 12px;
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
  color: white;
}

.btn-submit.btn-add {
  background: #10b981;
}

.btn-submit.btn-add:hover:not(:disabled) {
  background: #059669;
}

.btn-submit.btn-use {
  background: #f59e0b;
}

.btn-submit.btn-use:hover:not(:disabled) {
  background: #d97706;
}

.btn-submit:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
