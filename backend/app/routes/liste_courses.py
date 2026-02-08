from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from .. import schemas, models
from ..services.produit_service import ListeCoursesService

router = APIRouter(prefix="/api/liste-courses", tags=["liste-courses"])

@router.get("/", response_model=List[schemas.ListeCoursesItem])
def get_liste_courses(
    commerce_id: Optional[int] = None,
    achete: bool = False,
    db: Session = Depends(get_db)
):
    """
    Récupère la liste de courses
    - commerce_id: filtre par commerce (optionnel)
    - achete: afficher les articles achetés (défaut: False)
    """
    return ListeCoursesService.get_liste_courses(db, commerce_id, achete)

@router.get("/par-commerce")
def get_liste_par_commerce(db: Session = Depends(get_db)):
    """Récupère la liste de courses groupée par commerce"""
    items = ListeCoursesService.get_liste_courses(db, achete=False)
    
    # Grouper par commerce
    grouped = {}
    sans_commerce = []
    
    for item in items:
        if item.produit.commerce:
            commerce_nom = item.produit.commerce.nom
            if commerce_nom not in grouped:
                grouped[commerce_nom] = {
                    "commerce": item.produit.commerce,
                    "items": []
                }
            grouped[commerce_nom]["items"].append(item)
        else:
            sans_commerce.append(item)
    
    result = list(grouped.values())
    if sans_commerce:
        result.append({
            "commerce": None,
            "items": sans_commerce
        })
    
    return result

@router.post("/{item_id}/acheter")
def mark_as_bought(
    item_id: int,
    quantite_achetee: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """Marque un article comme acheté et l'ajoute au stock"""
    success = ListeCoursesService.mark_as_bought(db, item_id, quantite_achetee)
    if not success:
        raise HTTPException(status_code=404, detail="Article non trouvé")
    return {"message": "Article marqué comme acheté"}

@router.delete("/{item_id}")
def remove_from_liste(item_id: int, db: Session = Depends(get_db)):
    """Retire un article de la liste de courses"""
    success = ListeCoursesService.remove_from_liste(db, item_id)
    if not success:
        raise HTTPException(status_code=404, detail="Article non trouvé")
    return {"message": "Article retiré de la liste"}

@router.post("/add/{produit_id}")
def add_to_liste(
    produit_id: int,
    quantite: float = Query(1, gt=0),
    db: Session = Depends(get_db)
):
    """Ajoute manuellement un produit à la liste de courses"""
    # Vérifier que le produit existe
    produit = db.query(models.Produit).filter(models.Produit.id == produit_id).first()
    if not produit:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    
    # Vérifier si déjà dans la liste
    existing = db.query(models.ListeCourses).filter(
        models.ListeCourses.produit_id == produit_id,
        models.ListeCourses.achete == False
    ).first()
    
    if existing:
        existing.quantite_demandee += quantite
        db.commit()
        return {"message": "Quantité mise à jour"}
    
    # Ajouter à la liste
    item = models.ListeCourses(
        produit_id=produit_id,
        quantite_demandee=quantite
    )
    db.add(item)
    db.commit()
    
    return {"message": "Produit ajouté à la liste"}
