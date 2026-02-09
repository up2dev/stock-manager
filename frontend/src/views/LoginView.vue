<template>
    <div class="login-container">
        <div class="login-card">
            <div class="login-header">
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" class="logo">
                    <rect width="100" height="100" fill="#3B82F6" rx="20" />
                    <path d="M50 25L30 35V65L50 75L70 65V35L50 25Z" stroke="white" stroke-width="3" fill="none" />
                    <line x1="50" y1="25" x2="50" y2="50" stroke="white" stroke-width="3" />
                </svg>
                <h1>Stock Manager</h1>
                <p>Gestion des stocks alimentaires</p>
            </div>

            <form @submit.prevent="handleLogin" class="login-form">
                <div v-if="error" class="error-message">
                    {{ error }}
                </div>

                <div class="form-group">
                    <label for="username">Nom d'utilisateur</label>
                    <input id="username" v-model="username" type="text" placeholder="admin" required
                        autocomplete="username" :disabled="loading" />
                </div>

                <div class="form-group">
                    <label for="password">Mot de passe</label>
                    <input id="password" v-model="password" type="password" placeholder="••••••••" required
                        autocomplete="current-password" :disabled="loading" />
                </div>

                <button type="submit" class="btn-login" :disabled="loading">
                    <span v-if="loading">Connexion...</span>
                    <span v-else>Se connecter</span>
                </button>

                <div class="login-info">
                    <p>Par défaut : admin / admin123</p>
                    <p class="hint">Changez le mot de passe dans la configuration (.env)</p>
                </div>
            </form>
        </div>
    </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const username = ref('admin')
const password = ref('')
const error = ref(null)
const loading = ref(false)

const handleLogin = async () => {
    error.value = null
    loading.value = true

    try {
        await authStore.login(username.value, password.value)
        router.push('/')
    } catch (err) {
        console.error('Login error:', err)
        if (err.response?.status === 401) {
            error.value = 'Identifiants incorrects'
        } else {
            error.value = 'Erreur de connexion. Vérifiez que le serveur est démarré.'
        }
    } finally {
        loading.value = false
    }
}
</script>

<style scoped>
.login-container {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 20px;
}

.login-card {
    background: white;
    border-radius: 20px;
    padding: 48px;
    max-width: 440px;
    width: 100%;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.login-header {
    text-align: center;
    margin-bottom: 32px;
}

.logo {
    width: 80px;
    height: 80px;
    margin-bottom: 16px;
}

.login-header h1 {
    margin: 0 0 8px;
    font-size: 28px;
    color: #111827;
}

.login-header p {
    margin: 0;
    color: #6b7280;
    font-size: 14px;
}

.login-form {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.error-message {
    padding: 12px;
    background: #fee2e2;
    color: #dc2626;
    border-radius: 8px;
    font-size: 14px;
    text-align: center;
}

.form-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.form-group label {
    font-weight: 600;
    color: #374151;
    font-size: 14px;
}

.form-group input {
    padding: 14px;
    border: 2px solid #e5e7eb;
    border-radius: 10px;
    font-size: 16px;
    transition: border-color 0.2s;
}

.form-group input:focus {
    outline: none;
    border-color: #3b82f6;
}

.form-group input:disabled {
    background: #f3f4f6;
    cursor: not-allowed;
}

.btn-login {
    background: #3b82f6;
    color: white;
    border: none;
    padding: 14px;
    border-radius: 10px;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.2s;
    margin-top: 8px;
}

.btn-login:hover:not(:disabled) {
    background: #2563eb;
}

.btn-login:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}

.login-info {
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid #e5e7eb;
    text-align: center;
}

.login-info p {
    margin: 4px 0;
    font-size: 13px;
    color: #6b7280;
}

.login-info .hint {
    font-size: 12px;
    color: #9ca3af;
}

@media (max-width: 640px) {
    .login-card {
        padding: 32px 24px;
    }

    .login-header h1 {
        font-size: 24px;
    }
}
</style>