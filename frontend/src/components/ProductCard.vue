<template>
  <div class="product-card" :class="{ 'low-stock': isLowStock }">
    <div class="product-image">
      <img v-if="product.image_path" :src="product.image_path" :alt="product.nom" @error="handleImageError" />
      <div v-else class="no-image">
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
            d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
        </svg>
      </div>

      <div v-if="isLowStock" class="stock-badge low">
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
            d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
        </svg>
        Stock faible
      </div>
    </div>

    <div class="product-content">
      <h3 class="product-name">{{ product.nom }}</h3>

      <p v-if="product.description" class="product-description">
        {{ product.description }}
      </p>

      <div class="product-meta">
        <span v-if="product.categorie" class="category">
          {{ product.categorie }}
        </span>
        <span v-if="product.commerce" class="commerce" :style="{ borderColor: product.commerce.couleur }">
          {{ product.commerce.nom }}
        </span>
      </div>

      <div class="product-stock">
        <div class="stock-info">
          <span class="stock-label">Stock:</span>
          <span class="stock-value" :class="stockClass">
            {{ product.quantite_actuelle }} {{ product.unite }}
          </span>
        </div>
        <div class="stock-min">
          Min: {{ product.stock_minimum }} {{ product.unite }}
        </div>
      </div>

      <div class="product-actions">
        <button @click="$emit('use', product)" class="btn btn-use">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 12H4" />
          </svg>
          Utiliser
        </button>
        <button @click="$emit('add', product)" class="btn btn-add">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
          </svg>
          Ajouter
        </button>
        <button @click="$emit('edit', product)" class="btn btn-edit" title="Modifier">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
          </svg>
        </button>
        <button @click="$emit('delete', product)" class="btn btn-delete" title="Supprimer">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
          </svg>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  product: {
    type: Object,
    required: true
  }
})

defineEmits(['use', 'add', 'edit', 'delete'])

const isLowStock = computed(() =>
  props.product.quantite_actuelle < props.product.stock_minimum
)

const stockClass = computed(() => {
  if (props.product.quantite_actuelle === 0) return 'zero'
  if (isLowStock.value) return 'low'
  return 'ok'
})

const handleImageError = (e) => {
  e.target.style.display = 'none'
}
</script>

<style scoped>
.product-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  transition: transform 0.2s, box-shadow 0.2s;
}

.product-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.product-card.low-stock {
  border: 2px solid #ef4444;
}

.product-image {
  position: relative;
  width: 100%;
  height: 200px;
  background: #f3f4f6;
  display: flex;
  align-items: center;
  justify-content: center;
}

.product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-image {
  width: 80px;
  height: 80px;
  color: #9ca3af;
}

.no-image svg {
  width: 100%;
  height: 100%;
}

.stock-badge {
  position: absolute;
  top: 12px;
  right: 12px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 4px;
}

.stock-badge.low {
  background: #ef4444;
  color: white;
}

.stock-badge svg {
  width: 16px;
  height: 16px;
}

.product-content {
  padding: 16px;
}

.product-name {
  font-size: 18px;
  font-weight: 600;
  color: #111827;
  margin: 0 0 8px;
}

.product-description {
  font-size: 14px;
  color: #6b7280;
  margin: 0 0 12px;
  line-height: 1.5;
}

.product-meta {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.category,
.commerce {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 12px;
  font-weight: 500;
}

.category {
  background: #e0e7ff;
  color: #4f46e5;
}

.commerce {
  background: white;
  border: 2px solid;
  font-weight: 600;
}

.product-stock {
  background: #f9fafb;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 16px;
}

.stock-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.stock-label {
  font-size: 14px;
  color: #6b7280;
}

.stock-value {
  font-size: 18px;
  font-weight: 700;
}

.stock-value.ok {
  color: #10b981;
}

.stock-value.low {
  color: #f59e0b;
}

.stock-value.zero {
  color: #ef4444;
}

.stock-min {
  font-size: 12px;
  color: #9ca3af;
}

.product-actions {
  display: flex;
  gap: 8px;
}

.btn {
  flex: 1;
  padding: 10px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  transition: all 0.2s;
}

.btn svg {
  width: 16px;
  height: 16px;
}

.btn-use {
  background: #fee2e2;
  color: #dc2626;
}

.btn-use:hover {
  background: #fecaca;
}

.btn-add {
  background: #dcfce7;
  color: #16a34a;
}

.btn-add:hover {
  background: #bbf7d0;
}

.btn-edit {
  flex: 0 0 auto;
  width: 44px;
  background: #e5e7eb;
  color: #374151;
}

.btn-edit:hover {
  background: #d1d5db;
}

.btn-delete {
  flex: 0 0 auto;
  width: 44px;
  background: #fee2e2;
  color: #dc2626;
}

.btn-delete:hover {
  background: #fecaca;
}

@media (max-width: 640px) {
  .product-name {
    font-size: 16px;
  }

  .btn {
    font-size: 13px;
    padding: 8px;
  }

  .btn span {
    display: none;
  }
}
</style>