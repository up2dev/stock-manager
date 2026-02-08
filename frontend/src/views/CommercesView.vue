<template>
  <div class="commerces-view">
    <div class="header">
      <h1>Mes Commerces</h1>
      <button @click="showAddForm = true" class="btn-primary">
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
        </svg>
        Nouveau commerce
      </button>
    </div>

    <div v-if="commerceStore.loading" class="loading">Chargement...</div>

    <div v-else class="commerces-grid">
      <div 
        v-for="commerce in commerceStore.commerces" 
        :key="commerce.id"
        class="commerce-card"
        :style="{ borderLeftColor: commerce.couleur }"
      >
        <div class="commerce-header">
          <div class="commerce-icon" :style="{ background: commerce.couleur }">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
            </svg>
          </div>
          <h2>{{ commerce.nom }}</h2>
        </div>

        <div class="commerce-actions">
          <button @click="editCommerce(commerce)" class="btn-edit">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
            </svg>
            Modifier
          </button>
          <button @click="deleteCommerce(commerce)" class="btn-delete">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
            </svg>
            Supprimer
          </button>
        </div>
      </div>
    </div>

    <!-- Modal Ajout/Édition -->
    <div v-if="showAddForm || editingCommerce" class="modal" @click.self="closeForm">
      <div class="modal-content">
        <h2>{{ editingCommerce ? 'Modifier' : 'Nouveau' }} commerce</h2>
        
        <form @submit.prevent="saveCommerce">
          <div class="form-group">
            <label>Nom du commerce</label>
            <input 
              v-model="formData.nom" 
              type="text" 
              required
              placeholder="Ex: Auchan, Lidl, Carrefour..."
            />
          </div>

          <div class="form-group">
            <label>Couleur</label>
            <div class="color-picker">
              <input v-model="formData.couleur" type="color" />
              <span>{{ formData.couleur }}</span>
            </div>
          </div>

          <div class="form-actions">
            <button type="button" @click="closeForm" class="btn-cancel">
              Annuler
            </button>
            <button type="submit" class="btn-submit">
              {{ editingCommerce ? 'Mettre à jour' : 'Créer' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useCommerceStore } from '../stores/commerces'

const commerceStore = useCommerceStore()

const showAddForm = ref(false)
const editingCommerce = ref(null)

const formData = reactive({
  nom: '',
  couleur: '#3B82F6'
})

const resetForm = () => {
  formData.nom = ''
  formData.couleur = '#3B82F6'
}

const closeForm = () => {
  showAddForm.value = false
  editingCommerce.value = null
  resetForm()
}

const editCommerce = (commerce) => {
  editingCommerce.value = commerce
  formData.nom = commerce.nom
  formData.couleur = commerce.couleur
}

const saveCommerce = async () => {
  try {
    if (editingCommerce.value) {
      await commerceStore.updateCommerce(editingCommerce.value.id, {
        nom: formData.nom,
        couleur: formData.couleur
      })
    } else {
      await commerceStore.createCommerce({
        nom: formData.nom,
        couleur: formData.couleur
      })
    }
    closeForm()
  } catch (error) {
    alert('Erreur lors de la sauvegarde')
  }
}

const deleteCommerce = async (commerce) => {
  if (confirm(`Supprimer "${commerce.nom}" ?`)) {
    try {
      await commerceStore.deleteCommerce(commerce.id)
    } catch (error) {
      alert('Erreur lors de la suppression')
    }
  }
}

onMounted(() => {
  commerceStore.fetchCommerces()
})
</script>

<style scoped>
.commerces-view {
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

.loading {
  text-align: center;
  padding: 48px;
  color: #6b7280;
}

.commerces-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 24px;
}

.commerce-card {
  background: white;
  border-radius: 12px;
  border-left: 4px solid;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  transition: transform 0.2s, box-shadow 0.2s;
}

.commerce-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 16px rgba(0,0,0,0.15);
}

.commerce-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 20px;
}

.commerce-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.commerce-icon svg {
  width: 32px;
  height: 32px;
}

.commerce-header h2 {
  font-size: 20px;
  font-weight: 700;
  color: #111827;
  margin: 0;
}

.commerce-actions {
  display: flex;
  gap: 12px;
}

.btn-edit, .btn-delete {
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
  gap: 6px;
  transition: all 0.2s;
}

.btn-edit {
  background: #e0e7ff;
  color: #4f46e5;
}

.btn-edit:hover {
  background: #c7d2fe;
}

.btn-delete {
  background: #fee2e2;
  color: #dc2626;
}

.btn-delete:hover {
  background: #fecaca;
}

.btn-edit svg, .btn-delete svg {
  width: 16px;
  height: 16px;
}

.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 16px;
  padding: 32px;
  max-width: 500px;
  width: 90%;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-content h2 {
  margin: 0 0 24px;
  font-size: 24px;
  color: #111827;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
  color: #374151;
}

.form-group input[type="text"] {
  width: 100%;
  padding: 12px;
  border: 2px solid #e5e7eb;
  border-radius: 8px;
  font-size: 16px;
  transition: border-color 0.2s;
}

.form-group input[type="text"]:focus {
  outline: none;
  border-color: #3b82f6;
}

.color-picker {
  display: flex;
  align-items: center;
  gap: 12px;
}

.color-picker input[type="color"] {
  width: 60px;
  height: 40px;
  border: 2px solid #e5e7eb;
  border-radius: 8px;
  cursor: pointer;
}

.color-picker span {
  font-family: monospace;
  color: #6b7280;
  font-size: 14px;
}

.form-actions {
  display: flex;
  gap: 12px;
  margin-top: 24px;
}

.btn-cancel, .btn-submit {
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

.btn-submit:hover {
  background: #2563eb;
}
</style>
