from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from .. import schemas, models
from ..services.produit_service import ProduitService
from ..services.barcode_service import BarcodeService
import os
import uuid
from datetime import datetime

router = APIRouter(prefix="/api/produits", tags=["produits"])

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/app/uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.get("/", response_model=List[schemas.Produit])
def get_produits(
    skip: int = 0,
    limit: int = 100,
    categorie: Optional[str] = None,
    commerce_id: Optional[int] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Récupère la liste des produits avec filtres optionnels"""
    return ProduitService.get_produits(db, skip, limit, categorie, commerce_id, search)

@router.get("/low-stock", response_model=List[schemas.Produit])
def get_low_stock_produits(db: Session = Depends(get_db)):
    """Récupère les produits avec stock faible"""
    return ProduitService.get_produits_low_stock(db)

@router.get("/{produit_id}", response_model=schemas.Produit)
def get_produit(produit_id: int, db: Session = Depends(get_db)):
    """Récupère un produit par ID"""
    produit = ProduitService.get_produit(db, produit_id)
    if not produit:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    return produit

@router.get("/barcode/{code_barre}", response_model=schemas.Produit)
def get_produit_by_barcode(code_barre: str, db: Session = Depends(get_db)):
    """Récupère un produit par code-barres"""
    produit = ProduitService.get_produit_by_barcode(db, code_barre)
    if not produit:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    return produit

@router.post("/", response_model=schemas.Produit)
def create_produit(produit: schemas.ProduitCreate, db: Session = Depends(get_db)):
    """Crée un nouveau produit"""
    # Vérifier si le code-barres existe déjà
    if produit.code_barre:
        existing = ProduitService.get_produit_by_barcode(db, produit.code_barre)
        if existing:
            raise HTTPException(status_code=400, detail="Un produit avec ce code-barres existe déjà")
    
    return ProduitService.create_produit(db, produit)

@router.put("/{produit_id}", response_model=schemas.Produit)
def update_produit(
    produit_id: int,
    produit: schemas.ProduitUpdate,
    db: Session = Depends(get_db)
):
    """Met à jour un produit"""
    updated = ProduitService.update_produit(db, produit_id, produit)
    if not updated:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    return updated

@router.delete("/{produit_id}")
def delete_produit(produit_id: int, db: Session = Depends(get_db)):
    """Supprime un produit"""
    success = ProduitService.delete_produit(db, produit_id)
    if not success:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    return {"message": "Produit supprimé"}

@router.post("/{produit_id}/image")
async def upload_image(produit_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload une image pour un produit"""
    produit = ProduitService.get_produit(db, produit_id)
    if not produit:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    
    # Vérifier le type de fichier
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Le fichier doit être une image")
    
    # Générer un nom unique
    ext = os.path.splitext(file.filename)[1]
    filename = f"{uuid.uuid4()}{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    # Sauvegarder le fichier
    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)
    
    # Mettre à jour le produit
    produit.image_path = f"/uploads/{filename}"
    produit.date_modification = datetime.utcnow()
    db.commit()
    
    return {"image_path": produit.image_path}

@router.post("/{produit_id}/stock/add")
def add_stock(
    produit_id: int,
    quantite: float = Query(..., gt=0),
    commentaire: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Ajoute du stock à un produit"""
    produit = ProduitService.add_stock(db, produit_id, quantite, "achat", commentaire)
    if not produit:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    return produit

@router.post("/{produit_id}/stock/use")
def use_stock(
    produit_id: int,
    quantite: float = Query(..., gt=0),
    commentaire: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Utilise du stock (retire)"""
    produit = ProduitService.use_stock(db, produit_id, quantite, commentaire)
    if not produit:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    return produit

@router.post("/scan-barcode", response_model=schemas.BarcodeScanResponse)
async def scan_barcode(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Scanne un code-barres depuis une image"""
    content = await file.read()
    
    # Décoder le code-barres
    code_barre = BarcodeService.decode_barcode_from_bytes(content)
    
    if not code_barre:
        return schemas.BarcodeScanResponse(
            success=False,
            message="Aucun code-barres détecté dans l'image"
        )
    
    # Chercher le produit
    produit = ProduitService.get_produit_by_barcode(db, code_barre)
    
    return schemas.BarcodeScanResponse(
        success=True,
        code_barre=code_barre,
        produit=produit,
        message="Code-barres détecté" if produit else "Code-barres détecté mais produit non trouvé"
    )


@router.delete("/{produit_id}/image")
def delete_image(produit_id: int, db: Session = Depends(get_db)):
    """Supprime l'image d'un produit"""

    produit = ProduitService.get_produit(db, produit_id)
    if not produit:
        raise HTTPException(status_code=404, detail="Produit non trouvé")

    if not produit.image_path:
        raise HTTPException(status_code=400, detail="Aucune image à supprimer")

    # Chemin fichier physique
    filename = produit.image_path.replace("/uploads/", "")
    filepath = os.path.join(UPLOAD_DIR, filename)

    # Supprimer le fichier si existe
    if os.path.exists(filepath):
        os.remove(filepath)

    # Nettoyer en base
    produit.image_path = None
    produit.date_modification = datetime.utcnow()
    db.commit()

    return {"message": "Image supprimée"}
