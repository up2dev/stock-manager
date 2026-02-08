from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from .. import schemas, models

router = APIRouter(prefix="/api/commerces", tags=["commerces"])

@router.get("/", response_model=List[schemas.Commerce])
def get_commerces(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Récupère la liste des commerces"""
    return db.query(models.Commerce).offset(skip).limit(limit).all()

@router.get("/{commerce_id}", response_model=schemas.Commerce)
def get_commerce(commerce_id: int, db: Session = Depends(get_db)):
    """Récupère un commerce par ID"""
    commerce = db.query(models.Commerce).filter(models.Commerce.id == commerce_id).first()
    if not commerce:
        raise HTTPException(status_code=404, detail="Commerce non trouvé")
    return commerce

@router.post("/", response_model=schemas.Commerce)
def create_commerce(commerce: schemas.CommerceCreate, db: Session = Depends(get_db)):
    """Crée un nouveau commerce"""
    # Vérifier si le commerce existe déjà
    existing = db.query(models.Commerce).filter(models.Commerce.nom == commerce.nom).first()
    if existing:
        raise HTTPException(status_code=400, detail="Ce commerce existe déjà")
    
    db_commerce = models.Commerce(**commerce.model_dump())
    db.add(db_commerce)
    db.commit()
    db.refresh(db_commerce)
    return db_commerce

@router.put("/{commerce_id}", response_model=schemas.Commerce)
def update_commerce(commerce_id: int, commerce: schemas.CommerceCreate, db: Session = Depends(get_db)):
    """Met à jour un commerce"""
    db_commerce = db.query(models.Commerce).filter(models.Commerce.id == commerce_id).first()
    if not db_commerce:
        raise HTTPException(status_code=404, detail="Commerce non trouvé")
    
    db_commerce.nom = commerce.nom
    db_commerce.couleur = commerce.couleur
    db.commit()
    db.refresh(db_commerce)
    return db_commerce

@router.delete("/{commerce_id}")
def delete_commerce(commerce_id: int, db: Session = Depends(get_db)):
    """Supprime un commerce"""
    db_commerce = db.query(models.Commerce).filter(models.Commerce.id == commerce_id).first()
    if not db_commerce:
        raise HTTPException(status_code=404, detail="Commerce non trouvé")
    
    db.delete(db_commerce)
    db.commit()
    return {"message": "Commerce supprimé"}
