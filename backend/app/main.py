from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .database import init_db
from .routes import produits, commerces, liste_courses
import os

app = FastAPI(
    title="Stock Manager API",
    description="API pour gérer les stocks alimentaires d'un ménage",
    version="1.0.0"
)

# Configuration CORS pour permettre les requêtes depuis le frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En production, spécifier les domaines autorisés
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# IMPORTANT: Monter le dossier uploads AVANT les routes pour que StaticFiles fonctionne
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/app/uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Vérifier que le dossier existe et est accessible
print(f"📂 Tentative de montage de: {UPLOAD_DIR}")
print(f"📂 Existe: {os.path.exists(UPLOAD_DIR)}")
print(f"📂 Contenu: {os.listdir(UPLOAD_DIR) if os.path.exists(UPLOAD_DIR) else 'N/A'}")

if os.path.exists(UPLOAD_DIR) and os.path.isdir(UPLOAD_DIR):
    app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
    print(f"✅ Dossier uploads monté avec succès: {UPLOAD_DIR}")
else:
    print(f"❌ Impossible de monter le dossier uploads: {UPLOAD_DIR}")

# Inclure les routes APRÈS le montage des fichiers statiques
app.include_router(produits.router)
app.include_router(commerces.router)
app.include_router(liste_courses.router)

@app.on_event("startup")
def on_startup():
    """Initialise la base de données au démarrage"""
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
