import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'
import { useShoppingListStore } from './shoppingList'

const API_URL = '/api'

export const useProductStore = defineStore('products', () => {
  // State
  const produits = ref([])
  const produitsLowStock = ref([])
  const loading = ref(false)
  const error = ref(null)

  // Getters
  const produitsActifs = computed(() =>
    produits.value.filter(p => p.actif)
  )

  const produitsParCategorie = computed(() => {
    const grouped = {}
    produitsActifs.value.forEach(p => {
      const cat = p.categorie || 'Sans catégorie'
      if (!grouped[cat]) grouped[cat] = []
      grouped[cat].push(p)
    })
    return grouped
  })

  // ─── Rafraîchissement global après changement de stock ───
  async function _refreshAfterStockChange() {
    try {
      const shoppingStore = useShoppingListStore()
      await Promise.all([
        fetchProduits(),
        fetchLowStock(),
        shoppingStore.fetchShoppingList(),
      ])
    } catch (e) {
      console.error('Erreur refresh après changement stock:', e)
    }
  }

  // Actions
  async function fetchProduits(filters = {}) {
    loading.value = true
    error.value = null
    try {
      const params = new URLSearchParams()
      if (filters.search) params.append('search', filters.search)
      if (filters.categorie) params.append('categorie', filters.categorie)
      if (filters.commerce_id) params.append('commerce_id', filters.commerce_id)

      const response = await axios.get(`${API_URL}/produits?${params}`)
      produits.value = response.data
    } catch (e) {
      error.value = e.message
      console.error('Erreur chargement produits:', e)
    } finally {
      loading.value = false
    }
  }

  async function fetchLowStock() {
    try {
      const response = await axios.get(`${API_URL}/produits/low-stock`)
      produitsLowStock.value = response.data
    } catch (e) {
      console.error('Erreur chargement produits en rupture:', e)
    }
  }

  async function getProduit(id) {
    try {
      const response = await axios.get(`${API_URL}/produits/${id}`)
      return response.data
    } catch (e) {
      console.error('Erreur chargement produit:', e)
      throw e
    }
  }

  async function getProduitByBarcode(code) {
    try {
      const response = await axios.get(`${API_URL}/produits/barcode/${code}`)
      return response.data
    } catch (e) {
      console.error('Erreur chargement produit par code-barres:', e)
      return null
    }
  }

  async function createProduit(produitData) {
    try {
      const response = await axios.post(`${API_URL}/produits/`, produitData)
      await _refreshAfterStockChange()
      return response.data
    } catch (e) {
      console.error('Erreur création produit:', e)
      throw e
    }
  }

  async function updateProduit(id, produitData) {
    try {
      const response = await axios.put(`${API_URL}/produits/${id}`, produitData)
      await _refreshAfterStockChange()
      return response.data
    } catch (e) {
      console.error('Erreur mise à jour produit:', e)
      throw e
    }
  }

  async function deleteProduit(id) {
    try {
      await axios.delete(`${API_URL}/produits/${id}`)
      await _refreshAfterStockChange()
    } catch (e) {
      console.error('Erreur suppression produit:', e)
      throw e
    }
  }

  async function uploadImage(id, file) {
    try {
      const formData = new FormData()
      formData.append('file', file)
      const response = await axios.post(`${API_URL}/produits/${id}/image`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      return response.data
    } catch (e) {
      console.error('Erreur upload image:', e)
      throw e
    }
  }

  async function deleteImage(id) {
    try {
      await axios.delete(`${API_URL}/produits/${id}/image`)
    } catch (e) {
      console.error('Erreur suppression image:', e)
      throw e
    }
  }

  async function addStock(id, quantite, commentaire = null) {
    try {
      const params = new URLSearchParams({ quantite })
      if (commentaire) params.append('commentaire', commentaire)
      const response = await axios.post(`${API_URL}/produits/${id}/stock/add?${params}`)
      await _refreshAfterStockChange()
      return response.data
    } catch (e) {
      console.error('Erreur ajout stock:', e)
      throw e
    }
  }

  async function useStock(id, quantite, commentaire = null) {
    try {
      const params = new URLSearchParams({ quantite })
      if (commentaire) params.append('commentaire', commentaire)
      const response = await axios.post(`${API_URL}/produits/${id}/stock/use?${params}`)
      await _refreshAfterStockChange()
      return response.data
    } catch (e) {
      console.error('Erreur utilisation stock:', e)
      throw e
    }
  }

  async function scanBarcode(file) {
    try {
      const formData = new FormData()
      formData.append('file', file)
      const response = await axios.post(`${API_URL}/produits/scan-barcode`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      return response.data
    } catch (e) {
      console.error('Erreur scan code-barres:', e)
      throw e
    }
  }

  return {
    // State
    produits,
    produitsLowStock,
    loading,
    error,
    // Getters
    produitsActifs,
    produitsParCategorie,
    // Actions
    fetchProduits,
    fetchLowStock,
    getProduit,
    getProduitByBarcode,
    createProduit,
    updateProduit,
    deleteProduit,
    uploadImage,
    deleteImage,
    addStock,
    useStock,
    scanBarcode,
  }
})