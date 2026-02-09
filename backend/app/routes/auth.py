from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from ..auth import verify_password, create_access_token, create_refresh_token, verify_token, get_password_hash
import os

router = APIRouter(prefix="/api/auth", tags=["auth"])
security = HTTPBearer()

# Modèles Pydantic
class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshRequest(BaseModel):
    refresh_token: str

# Configuration utilisateur (simple - 1 seul utilisateur admin)
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
# Hash du mot de passe au premier accès, pas au démarrage du module
_admin_password_hash = None

def get_admin_password_hash():
    """Récupère le hash du mot de passe admin (lazy loading)"""
    global _admin_password_hash
    if _admin_password_hash is None:
        admin_password = os.getenv("ADMIN_PASSWORD", "admin123")
        # Limiter à 72 bytes pour bcrypt
        if len(admin_password.encode('utf-8')) > 72:
            admin_password = admin_password[:72]
        _admin_password_hash = get_password_hash(admin_password)
    return _admin_password_hash

@router.post("/login", response_model=LoginResponse)
async def login(credentials: LoginRequest):
    """Connexion utilisateur"""
    # Vérifier les credentials
    if credentials.username != ADMIN_USERNAME:
        raise HTTPException(status_code=401, detail="Identifiants incorrects")
    
    # Limiter le mot de passe à 72 bytes pour bcrypt
    password = credentials.password
    if len(password.encode('utf-8')) > 72:
        password = password[:72]
    
    if not verify_password(password, get_admin_password_hash()):
        raise HTTPException(status_code=401, detail="Identifiants incorrects")
    
    # Créer les tokens
    access_token = create_access_token(data={"sub": credentials.username})
    refresh_token = create_refresh_token(data={"sub": credentials.username})
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.post("/refresh", response_model=LoginResponse)
async def refresh(request: RefreshRequest):
    """Rafraîchir le token d'accès"""
    # Vérifier le refresh token
    payload = verify_token(request.refresh_token, token_type="refresh")
    if payload is None:
        raise HTTPException(status_code=401, detail="Token invalide ou expiré")
    
    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=401, detail="Token invalide")
    
    # Créer de nouveaux tokens
    access_token = create_access_token(data={"sub": username})
    refresh_token = create_refresh_token(data={"sub": username})
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.post("/logout")
async def logout():
    """Déconnexion (côté client seulement - suppression des tokens)"""
    return {"message": "Déconnecté avec succès"}

@router.get("/me")
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Récupère l'utilisateur actuel"""
    token = credentials.credentials
    payload = verify_token(token)
    
    if payload is None:
        raise HTTPException(status_code=401, detail="Token invalide ou expiré")
    
    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=401, detail="Token invalide")
    
    return {
        "username": username,
        "is_admin": username == ADMIN_USERNAME
    }