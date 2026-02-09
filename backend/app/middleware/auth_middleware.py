from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from ..auth import get_current_user_from_token

class AuthMiddleware(BaseHTTPMiddleware):
    """Middleware pour protéger les routes API"""
    
    # Routes publiques (pas besoin d'authentification)
    PUBLIC_ROUTES = [
        "/",
        "/health",
        "/docs",
        "/openapi.json",
        "/api/auth/login",
        "/api/auth/refresh",
    ]
    
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        
        # Laisser passer les routes publiques et les fichiers statiques
        if path in self.PUBLIC_ROUTES or path.startswith("/uploads/"):
            return await call_next(request)
        
        # Vérifier l'authentification pour les routes API
        if path.startswith("/api/"):
            auth_header = request.headers.get("Authorization")
            
            if not auth_header or not auth_header.startswith("Bearer "):
                raise HTTPException(status_code=401, detail="Non authentifié")
            
            token = auth_header.replace("Bearer ", "")
            username = get_current_user_from_token(token)
            
            if username is None:
                raise HTTPException(status_code=401, detail="Token invalide ou expiré")
            
            # Ajouter l'utilisateur au state de la requête
            request.state.user = username
        
        return await call_next(request)