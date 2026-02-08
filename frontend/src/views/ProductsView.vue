<template>
  <div class="products-view">
    <div class="header">
      <h1>Mes Produits</h1>
      <div class="header-actions">
        <button @click="showScanner = !showScanner" class="btn-icon">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M12 4v1m6 11h2m-6 0h-2v4m0-11v3m0 0h.01M12 12h4.01M16 20h4M4 12h4m12 0h.01M5 8h2a1 1 0 001-1V5a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1zm12 0h2a1 1 0 001-1V5a1 1 0 00-1-1h-2a1 1 0 00-1 1v2a1 1 0 001 1zM5 20h2a1 1 0 001-1v-2a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1z" />
          </svg>
        </button>
        <button @click="showAddProduct = true" class="btn-primary">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
          </svg>
          Nouveau produit
        </button>
      </div>
    </div>

    <!-- Scanner de code-barres -->
    <div v-if="showScanner" class="scanner-panel">
      <BarcodeScanner @scanned="handleBarcodeScan" @error="handleScanError" />
    </div>

    <!-- Filtres -->
    <div class="filters">
      <input v-model="search" type="text" placeholder="Rechercher un produit..." class="search-input" />
      <select v-model="selectedCategorie" class="filter-select">
        <option value="">Toutes les catégories</option>
        <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
      </select>
      <select v-model="selectedCommerce" class="filter-select">
        <option value="">Tous les commerces</option>
        <option v-for="commerce in commerceStore.commerces" :key="commerce.id" :value="commerce.id">
          {{ commerce.nom }}
        </option>
      </select>
    </div>

    <!-- Alerte stock faible -->
    <div v-if="productStore.produitsLowStock.length > 0" class="alert-low-stock">
      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
          d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
      </svg>
      {{ productStore.produitsLowStock.length }} produit(s) en stock faible
    </div>

    <!-- Loading -->
    <div v-if="productStore.loading" class="loading">Chargement...</div>

    <!-- Liste des produits -->
    <div v-else class="products-grid">
      <ProductCard v-for="product in filteredProducts" :key="product.id" :product="product" @use="handleUseStock"
        @add="handleAddStock" @edit="handleEditProduct" @delete="handleDeleteProduct" />
    </div>

    <div v-if="!productStore.loading && filteredProducts.length === 0" class="empty-state">
      <p>Aucun produit trouvé</p>
    </div>

    <!-- Modals -->
    <StockModal v-if="showStockModal" :product="selectedProduct" :type="stockModalType" @close="showStockModal = false"
      @submit="handleStockSubmit" />

    <ProductFormModal v-if="showAddProduct" :product="selectedProduct" @close="closeProductModal"
      @submit="handleProductCreated" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useProductStore } from '../stores/products'
import { useCommerceStore } from '../stores/commerces'
import ProductCard from '../components/ProductCard.vue'
import BarcodeScanner from '../components/BarcodeScanner.vue'
import StockModal from '../components/StockModal.vue'
import ProductFormModal from '../components/ProductFormModal.vue'

const productStore = useProductStore()
const commerceStore = useCommerceStore()

const search = ref('')
const selectedCategorie = ref('')
const selectedCommerce = ref('')
const showScanner = ref(false)
const showAddProduct = ref(false)
const showStockModal = ref(false)
const selectedProduct = ref(null)
const stockModalType = ref('use')

const categories = computed(() => {
  const cats = new Set()
  productStore.produits.forEach(p => {
    if (p.categorie) cats.add(p.categorie)
  })
  return Array.from(cats).sort()
})

const filteredProducts = computed(() => {
  let results = productStore.produits

  if (search.value) {
    const term = search.value.toLowerCase()
    results = results.filter(p =>
      p.nom.toLowerCase().includes(term) ||
      (p.description && p.description.toLowerCase().includes(term)) ||
      (p.code_barre && p.code_barre.includes(term))
    )
  }

  if (selectedCategorie.value) {
    results = results.filter(p => p.categorie === selectedCategorie.value)
  }

  if (selectedCommerce.value) {
    results = results.filter(p => p.commerce_id === parseInt(selectedCommerce.value))
  }

  return results
})

const handleDeleteProduct = async (product) => {
  if (confirm(`Êtes-vous sûr de vouloir supprimer "${product.nom}" ?\n\nCette action est irréversible.`)) {
    try {
      await productStore.deleteProduit(product.id)
      await productStore.fetchProduits()
    } catch (error) {
      console.error('Erreur:', error)
      alert('Erreur lors de la suppression du produit')
    }
  }
}


const handleBarcodeScan = async (scanResult) => {
  const barcode = scanResult.code
  const format = scanResult.format || 'inconnu'

  console.log(`📦 Code-barres scanné [${format}]: ${barcode}`)
  try {
    const produit = await productStore.getProduitByBarcode(barcode)
    if (produit) {
      selectedProduct.value = produit
      showStockModal.value = true
      stockModalType.value = 'use'
    } else {
      alert('Produit non trouvé pour ce code-barres')
    }
  } catch (error) {
    console.error('Erreur:', error)
  }
  showScanner.value = false
}

const handleScanError = (error) => {
  console.error('Erreur scan:', error)
  alert('Erreur lors du scan: ' + error)
}

const handleUseStock = (product) => {
  selectedProduct.value = product
  stockModalType.value = 'use'
  showStockModal.value = true
}

const handleAddStock = (product) => {
  selectedProduct.value = product
  stockModalType.value = 'add'
  showStockModal.value = true
}

const handleEditProduct = (product) => {
  selectedProduct.value = product
  showAddProduct.value = true
}

const closeProductModal = () => {
  showAddProduct.value = false
  selectedProduct.value = null
}

const handleStockSubmit = async ({ quantite, commentaire }) => {
  try {
    if (stockModalType.value === 'use') {
      await productStore.useStock(selectedProduct.value.id, quantite, commentaire)
    } else {
      await productStore.addStock(selectedProduct.value.id, quantite, commentaire)
    }
    showStockModal.value = false
    await productStore.fetchProduits()
  } catch (error) {
    console.error('Erreur:', error)
    alert('Erreur lors de la mise à jour du stock')
  }
}

const handleProductCreated = async () => {
  showAddProduct.value = false
  selectedProduct.value = null
  await productStore.fetchProduits()
}

onMounted(async () => {
  await Promise.all([
    productStore.fetchProduits(),
    productStore.fetchLowStock(),
    commerceStore.fetchCommerces()
  ])
})

watch([search, selectedCategorie, selectedCommerce], () => {
  // Les filtres sont réactifs via computed
})
</script>

<style scoped>
.products-view {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.header h1 {
  font-size: 28px;
  font-weight: 700;
  color: #111827;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.btn-icon {
  width: 48px;
  height: 48px;
  border: none;
  background: white;
  border-radius: 12px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  transition: all 0.2s;
}

.btn-icon:hover {
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.btn-icon svg {
  width: 24px;
  height: 24px;
  color: #374151;
}

.btn-primary {
  background: #3b82f6;
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: background 0.2s;
}

.btn-primary:hover {
  background: #2563eb;
}

.btn-primary svg {
  width: 20px;
  height: 20px;
}

.scanner-panel {
  background: white;
  padding: 24px;
  border-radius: 12px;
  margin-bottom: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.filters {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr;
  gap: 12px;
  margin-bottom: 24px;
}

.search-input,
.filter-select {
  padding: 12px 16px;
  border: 2px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;
  transition: border-color 0.2s;
}

.search-input:focus,
.filter-select:focus {
  outline: none;
  border-color: #3b82f6;
}

.alert-low-stock {
  background: #fef2f2;
  border: 2px solid #fecaca;
  color: #991b1b;
  padding: 16px;
  border-radius: 12px;
  margin-bottom: 24px;
  display: flex;
  align-items: center;
  gap: 12px;
  font-weight: 600;
}

.alert-low-stock svg {
  width: 24px;
  height: 24px;
  flex-shrink: 0;
}

.loading {
  text-align: center;
  padding: 48px;
  color: #6b7280;
  font-size: 18px;
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 24px;
}

.empty-state {
  text-align: center;
  padding: 64px 20px;
  color: #9ca3af;
}

.empty-state p {
  font-size: 18px;
  margin: 0;
}

@media (max-width: 768px) {
  .header {
    flex-direction: column;
    align-items: stretch;
    gap: 16px;
  }

  .header-actions {
    justify-content: flex-end;
  }

  .filters {
    grid-template-columns: 1fr;
  }

  .products-grid {
    grid-template-columns: 1fr;
  }
}
</style>
