import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'

// Utiliser une URL relative pour que le proxy Nginx fonctionne
const API_URL = '/api'

export const useCommerceStore = defineStore('commerces', () => {
  const commerces = ref([])
  const loading = ref(false)

  async function fetchCommerces() {
    loading.value = true
    try {
      const response = await axios.get(`${API_URL}/commerces/`)
      commerces.value = response.data
    } catch (e) {
      console.error('Erreur chargement commerces:', e)
    } finally {
      loading.value = false
    }
  }

  async function createCommerce(commerceData) {
    try {
      const response = await axios.post(`${API_URL}/commerces/`, commerceData)
      commerces.value.push(response.data)
      return response.data
    } catch (e) {
      console.error('Erreur création commerce:', e)
      throw e
    }
  }

  async function updateCommerce(id, commerceData) {
    try {
      const response = await axios.put(`${API_URL}/commerces/${id}`, commerceData)
      const index = commerces.value.findIndex(c => c.id === id)
      if (index !== -1) {
        commerces.value[index] = response.data
      }
      return response.data
    } catch (e) {
      console.error('Erreur mise à jour commerce:', e)
      throw e
    }
  }

  async function deleteCommerce(id) {
    try {
      await axios.delete(`${API_URL}/commerces/${id}`)
      commerces.value = commerces.value.filter(c => c.id !== id)
    } catch (e) {
      console.error('Erreur suppression commerce:', e)
      throw e
    }
  }

  return {
    commerces,
    loading,
    fetchCommerces,
    createCommerce,
    updateCommerce,
    deleteCommerce
  }
})
