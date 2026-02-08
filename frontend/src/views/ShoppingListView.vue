<template>
  <div class="shopping-list-view">
    <div class="header">
      <h1>Liste de Courses</h1>
      <div class="header-info">
        <span class="badge">{{ shoppingStore.totalItems }} articles</span>
      </div>
    </div>

    <div v-if="shoppingStore.loading" class="loading">Chargement...</div>

    <div v-else-if="shoppingStore.groupedItems.length === 0" class="empty-state">
      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
      </svg>
      <p>Votre liste de courses est vide</p>
      <p class="empty-hint">Les produits avec un stock faible seront automatiquement ajoutés</p>
    </div>

    <div v-else class="commerce-groups">
      <div 
        v-for="group in shoppingStore.groupedItems" 
        :key="group.commerce?.id || 'sans-commerce'"
        class="commerce-group"
      >
        <div class="commerce-header" :style="group.commerce ? { borderLeftColor: group.commerce.couleur } : {}">
          <h2>
            <svg v-if="!group.commerce" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
            </svg>
            <svg v-else xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z" />
            </svg>
            {{ group.commerce?.nom || 'Commerce non défini' }}
          </h2>
          <span class="item-count">{{ group.items.length }} article(s)</span>
        </div>

        <div class="items-list">
          <div 
            v-for="item in group.items" 
            :key="item.id"
            class="shopping-item"
          >
            <div class="item-image">
              <img 
                v-if="item.produit.image_path" 
                :src="item.produit.image_path" 
                :alt="item.produit.nom"
              />
              <div v-else class="no-image">
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                </svg>
              </div>
            </div>

            <div class="item-info">
              <h3>{{ item.produit.nom }}</h3>
              <div class="item-meta">
                <span class="quantity">{{ item.quantite_demandee }} {{ item.produit.unite }}</span>
                <span v-if="item.produit.prix_moyen" class="price">
                  ~{{ (item.produit.prix_moyen * item.quantite_demandee).toFixed(2) }}€
                </span>
              </div>
            </div>

            <div class="item-actions">
              <button @click="markAsBought(item)" class="btn-check" title="Marquer comme acheté">
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                </svg>
              </button>
              <button @click="removeItem(item)" class="btn-delete" title="Retirer de la liste">
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useShoppingListStore } from '../stores/shoppingList'

const shoppingStore = useShoppingListStore()

const markAsBought = async (item) => {
  if (confirm(`Marquer "${item.produit.nom}" comme acheté ?`)) {
    try {
      await shoppingStore.markAsBought(item.id, item.quantite_demandee)
    } catch (error) {
      console.error('Erreur:', error)
      alert('Erreur lors de la mise à jour')
    }
  }
}

const removeItem = async (item) => {
  if (confirm(`Retirer "${item.produit.nom}" de la liste ?`)) {
    try {
      await shoppingStore.removeItem(item.id)
    } catch (error) {
      console.error('Erreur:', error)
      alert('Erreur lors de la suppression')
    }
  }
}

onMounted(async () => {
  await shoppingStore.fetchGroupedByCommerce()
})
</script>

<style scoped>
.shopping-list-view {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32px;
}

.header h1 {
  font-size: 28px;
  font-weight: 700;
  color: #111827;
  margin: 0;
}

.badge {
  background: #3b82f6;
  color: white;
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 600;
}

.loading {
  text-align: center;
  padding: 48px;
  color: #6b7280;
  font-size: 18px;
}

.empty-state {
  text-align: center;
  padding: 64px 20px;
  color: #9ca3af;
}

.empty-state svg {
  width: 64px;
  height: 64px;
  margin: 0 auto 16px;
}

.empty-state p {
  font-size: 18px;
  margin: 8px 0;
}

.empty-hint {
  font-size: 14px;
  color: #d1d5db;
}

.commerce-groups {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.commerce-group {
  background: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow: hidden;
}

.commerce-header {
  padding: 20px 24px;
  background: #f9fafb;
  border-left: 4px solid #3b82f6;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.commerce-header h2 {
  font-size: 20px;
  font-weight: 700;
  color: #111827;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 12px;
}

.commerce-header svg {
  width: 24px;
  height: 24px;
}

.item-count {
  color: #6b7280;
  font-size: 14px;
  font-weight: 600;
}

.items-list {
  padding: 8px;
}

.shopping-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  border-bottom: 1px solid #f3f4f6;
  transition: background 0.2s;
}

.shopping-item:last-child {
  border-bottom: none;
}

.shopping-item:hover {
  background: #f9fafb;
}

.item-image {
  width: 64px;
  height: 64px;
  flex-shrink: 0;
  border-radius: 8px;
  overflow: hidden;
  background: #f3f4f6;
  display: flex;
  align-items: center;
  justify-content: center;
}

.item-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-image {
  width: 32px;
  height: 32px;
  color: #9ca3af;
}

.no-image svg {
  width: 100%;
  height: 100%;
}

.item-info {
  flex: 1;
}

.item-info h3 {
  font-size: 16px;
  font-weight: 600;
  color: #111827;
  margin: 0 0 4px;
}

.item-meta {
  display: flex;
  gap: 16px;
  font-size: 14px;
  color: #6b7280;
}

.quantity {
  font-weight: 600;
}

.price {
  color: #10b981;
  font-weight: 600;
}

.item-actions {
  display: flex;
  gap: 8px;
}

.btn-check, .btn-delete {
  width: 40px;
  height: 40px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.btn-check {
  background: #dcfce7;
  color: #16a34a;
}

.btn-check:hover {
  background: #bbf7d0;
}

.btn-delete {
  background: #fee2e2;
  color: #dc2626;
}

.btn-delete:hover {
  background: #fecaca;
}

.btn-check svg, .btn-delete svg {
  width: 20px;
  height: 20px;
}

@media (max-width: 640px) {
  .shopping-item {
    gap: 12px;
  }

  .item-image {
    width: 48px;
    height: 48px;
  }

  .item-info h3 {
    font-size: 14px;
  }

  .item-meta {
    font-size: 13px;
  }

  .btn-check, .btn-delete {
    width: 36px;
    height: 36px;
  }
}
</style>
