from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware
from .middleware.auth_middleware import AuthMiddleware
from .database import init_db
from .routes import produits, commerces, liste_courses, auth
import os


# ─── Middleware pour gérer HTTPS derrière un reverse proxy ───
class ForceHTTPSMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.headers.get("x-forwarded-proto") == "https":
            request.scope["scheme"] = "https"
        response = await call_next(request)
        return response


app = FastAPI(
    title="Stock Manager API",
    description="API pour gérer les stocks alimentaires d'un ménage",
    version="1.0.0",
    # Empêcher FastAPI de générer des redirects HTTP
    # quand on est derrière un proxy HTTPS
    root_path="",
)

# ─── Middleware HTTPS (doit être ajouté AVANT CORS) ───
app.add_middleware(ForceHTTPSMiddleware)

# ─── Configuration CORS ───
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(AuthMiddleware)

# ─── Montage du dossier uploads ───
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/app/uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

print(f"📂 Tentative de montage de: {UPLOAD_DIR}")
print(f"📂 Existe: {os.path.exists(UPLOAD_DIR)}")
print(f"📂 Contenu: {os.listdir(UPLOAD_DIR) if os.path.exists(UPLOAD_DIR) else 'N/A'}")

if os.path.exists(UPLOAD_DIR) and os.path.isdir(UPLOAD_DIR):
    app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
    print(f"✅ Dossier uploads monté avec succès: {UPLOAD_DIR}")
else:
    print(f"❌ Impossible de monter le dossier uploads: {UPLOAD_DIR}")

# ─── Routes ───
app.include_router(auth.router)
app.include_router(produits.router)
app.include_router(commerces.router)
app.include_router(liste_courses.router)


@app.on_event("startup")
def on_startup():
    init_db()
    print("Base de données initialisée")


@app.get("/")
def root():
    return {
        "message": "Stock Manager API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}