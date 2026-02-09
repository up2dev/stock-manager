import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

const API_URL = '/api/auth'

export const useAuthStore = defineStore('auth', () => {
    const accessToken = ref(localStorage.getItem('access_token') || null)
    const refreshToken = ref(localStorage.getItem('refresh_token') || null)
    const user = ref(null)
    const loading = ref(false)

    const isAuthenticated = computed(() => !!accessToken.value)

    // Configurer axios pour inclure le token dans toutes les requêtes
    const setupAxiosInterceptors = () => {
        axios.interceptors.request.use(
            (config) => {
                if (accessToken.value) {
                    config.headers.Authorization = `Bearer ${accessToken.value}`
                }
                return config
            },
            (error) => Promise.reject(error)
        )

        // Intercepteur pour gérer l'expiration du token
        axios.interceptors.response.use(
            (response) => response,
            async (error) => {
                const originalRequest = error.config

                // Si 401 et qu'on a un refresh token, essayer de rafraîchir
                if (error.response?.status === 401 && !originalRequest._retry && refreshToken.value) {
                    originalRequest._retry = true

                    try {
                        await refreshAccessToken()
                        // Réessayer la requête originale avec le nouveau token
                        originalRequest.headers.Authorization = `Bearer ${accessToken.value}`
                        return axios(originalRequest)
                    } catch (refreshError) {
                        // Échec du refresh, déconnecter l'utilisateur
                        logout()
                        window.location.href = '/login'
                        return Promise.reject(refreshError)
                    }
                }

                return Promise.reject(error)
            }
        )
    }

    async function login(username, password) {
        loading.value = true
        try {
            const response = await axios.post(`${API_URL}/login`, {
                username,
                password
            })

            accessToken.value = response.data.access_token
            refreshToken.value = response.data.refresh_token

            // Sauvegarder dans localStorage
            localStorage.setItem('access_token', accessToken.value)
            localStorage.setItem('refresh_token', refreshToken.value)

            // Récupérer les infos utilisateur
            await fetchUser()

            return true
        } catch (error) {
            console.error('Erreur login:', error)
            throw error
        } finally {
            loading.value = false
        }
    }

    async function refreshAccessToken() {
        if (!refreshToken.value) {
            throw new Error('No refresh token')
        }

        const response = await axios.post(`${API_URL}/refresh`, {
            refresh_token: refreshToken.value
        })

        accessToken.value = response.data.access_token
        refreshToken.value = response.data.refresh_token

        localStorage.setItem('access_token', accessToken.value)
        localStorage.setItem('refresh_token', refreshToken.value)
    }

    async function fetchUser() {
        try {
            const response = await axios.get(`${API_URL}/me`)
            user.value = response.data
        } catch (error) {
            console.error('Erreur récupération user:', error)
        }
    }

    function logout() {
        accessToken.value = null
        refreshToken.value = null
        user.value = null

        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
    }

    // Initialiser les intercepteurs au chargement du store
    setupAxiosInterceptors()

    // Si on a un token, récupérer les infos utilisateur
    if (accessToken.value) {
        fetchUser()
    }

    return {
        accessToken,
        refreshToken,
        user,
        loading,
        isAuthenticated,
        login,
        logout,
        fetchUser,
        refreshAccessToken
    }
})