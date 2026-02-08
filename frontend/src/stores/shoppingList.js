import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

// Utiliser une URL relative pour que le proxy Nginx fonctionne
const API_URL = '/api'

export const useShoppingListStore = defineStore('shoppingList', () => {
  const items = ref([])
  const groupedItems = ref([])
  const loading = ref(false)

  const totalItems = computed(() => items.value.length)
  
  const totalQuantite = computed(() => 
    items.value.reduce((sum, item) => sum + item.quantite_demandee, 0)
  )

  async function fetchShoppingList(commerceId = null) {
    loading.value = true
    try {
      const params = new URLSearchParams({ achete: 'false' })
      if (commerceId) params.append('commerce_id', commerceId)
      
      const response = await axios.get(`${API_URL}/liste-courses/?${params}`)
      items.value = response.data
    } catch (e) {
      console.error('Erreur chargement liste de courses:', e)
    } finally {
      loading.value = false
    }
  }

  async function fetchGroupedByCommerce() {
    loading.value = true
    try {
      const response = await axios.get(`${API_URL}/liste-courses/par-commerce`)
      groupedItems.value = response.data
    } catch (e) {
      console.error('Erreur chargement liste groupée:', e)
    } finally {
      loading.value = false
    }
  }

  async function markAsBought(itemId, quantiteAchetee = null) {
    try {
      const params = quantiteAchetee ? `?quantite_achetee=${quantiteAchetee}` : ''
      await axios.post(`${API_URL}/liste-courses/${itemId}/acheter${params}`)
      
      // Retirer de la liste
      items.value = items.value.filter(item => item.id !== itemId)
      
      // Rafraîchir la liste groupée si nécessaire
      if (groupedItems.value.length > 0) {
        await fetchGroupedByCommerce()
      }
    } catch (e) {
      console.error('Erreur marquer comme acheté:', e)
      throw e
    }
  }

  async function removeItem(itemId) {
    try {
      await axios.delete(`${API_URL}/liste-courses/${itemId}`)
      items.value = items.value.filter(item => item.id !== itemId)
      
      if (groupedItems.value.length > 0) {
        await fetchGroupedByCommerce()
      }
    } catch (e) {
      console.error('Erreur retrait item:', e)
      throw e
    }
  }

  async function addItem(produitId, quantite = 1) {
    try {
      const params = new URLSearchParams({ quantite })
      await axios.post(`${API_URL}/liste-courses/add/${produitId}?${params}`)
      await fetchShoppingList()
    } catch (e) {
      console.error('Erreur ajout à la liste:', e)
      throw e
    }
  }

  return {
    items,
    groupedItems,
    loading,
    totalItems,
    totalQuantite,
    fetchShoppingList,
    fetchGroupedByCommerce,
    markAsBought,
    removeItem,
    addItem
  }
})
