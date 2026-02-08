from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import List, Optional
from datetime import datetime
from .. import models, schemas


class ProduitService:
    """Service pour gérer les produits et le stock"""

    @staticmethod
    def get_produits(db: Session, skip: int = 0, limit: int = 100,
                     categorie: Optional[str] = None,
                     commerce_id: Optional[int] = None,
                     search: Optional[str] = None) -> List[models.Produit]:
        query = db.query(models.Produit).filter(models.Produit.actif == True)

        if categorie:
            query = query.filter(models.Produit.categorie == categorie)
        if commerce_id:
            query = query.filter(models.Produit.commerce_id == commerce_id)
        if search:
            query = query.filter(
                or_(
                    models.Produit.nom.contains(search),
                    models.Produit.description.contains(search),
                    models.Produit.code_barre.contains(search)
                )
            )

        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_produit(db: Session, produit_id: int) -> Optional[models.Produit]:
        return db.query(models.Produit).filter(models.Produit.id == produit_id).first()

    @staticmethod
    def get_produit_by_barcode(db: Session, code_barre: str) -> Optional[models.Produit]:
        return db.query(models.Produit).filter(models.Produit.code_barre == code_barre).first()

    @staticmethod
    def create_produit(db: Session, produit: schemas.ProduitCreate) -> models.Produit:
        db_produit = models.Produit(**produit.model_dump())
        db.add(db_produit)
        db.commit()
        db.refresh(db_produit)

        ProduitService._check_and_update_shopping_list(db, db_produit)

        return db_produit

    @staticmethod
    def update_produit(db: Session, produit_id: int, produit: schemas.ProduitUpdate) -> Optional[models.Produit]:
        db_produit = ProduitService.get_produit(db, produit_id)
        if not db_produit:
            return None

        update_data = produit.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_produit, key, value)

        db_produit.date_modification = datetime.utcnow()
        db.commit()
        db.refresh(db_produit)

        ProduitService._check_and_update_shopping_list(db, db_produit)

        return db_produit

    @staticmethod
    def delete_produit(db: Session, produit_id: int) -> bool:
        db_produit = ProduitService.get_produit(db, produit_id)
        if not db_produit:
            return False

        db_produit.actif = False

        # Retirer de la liste de courses si présent
        existing = db.query(models.ListeCourses).filter(
            and_(
                models.ListeCourses.produit_id == produit_id,
                models.ListeCourses.achete == False
            )
        ).first()
        if existing:
            db.delete(existing)

        db.commit()
        return True

    @staticmethod
    def add_stock(db: Session, produit_id: int, quantite: float,
                  type_mouvement: str = "achat", commentaire: Optional[str] = None) -> models.Produit:
        db_produit = ProduitService.get_produit(db, produit_id)
        if not db_produit:
            return None

        mouvement = models.MouvementStock(
            produit_id=produit_id,
            quantite=quantite,
            type_mouvement=type_mouvement,
            commentaire=commentaire
        )
        db.add(mouvement)

        db_produit.quantite_actuelle += quantite

        # Empêcher le stock négatif
        if db_produit.quantite_actuelle < 0:
            db_produit.quantite_actuelle = 0

        db.commit()
        db.refresh(db_produit)

        ProduitService._check_and_update_shopping_list(db, db_produit)

        return db_produit

    @staticmethod
    def use_stock(db: Session, produit_id: int, quantite: float,
                  commentaire: Optional[str] = None) -> models.Produit:
        return ProduitService.add_stock(db, produit_id, -abs(quantite),
                                        "utilisation", commentaire)

    @staticmethod
    def get_produits_low_stock(db: Session) -> List[models.Produit]:
        return db.query(models.Produit).filter(
            and_(
                models.Produit.actif == True,
                models.Produit.quantite_actuelle < models.Produit.stock_minimum
            )
        ).all()

    @staticmethod
    def _check_and_update_shopping_list(db: Session, produit: models.Produit):
        """
        Met à jour la liste de courses :
        - Stock < minimum → ajouter ou METTRE À JOUR la quantité
        - Stock >= minimum → retirer de la liste
        """
        existing = db.query(models.ListeCourses).filter(
            and_(
                models.ListeCourses.produit_id == produit.id,
                models.ListeCourses.achete == False
            )
        ).first()

        if produit.quantite_actuelle < produit.stock_minimum:
            # ─── Stock insuffisant : calculer combien il faut acheter ───
            quantite_manquante = produit.stock_minimum - produit.quantite_actuelle
            quantite_a_acheter = max(1, quantite_manquante)

            if existing:
                # ─── CORRECTION : mettre à jour la quantité ───
                existing.quantite_demandee = quantite_a_acheter
            else:
                # Créer un nouvel item
                item = models.ListeCourses(
                    produit_id=produit.id,
                    quantite_demandee=quantite_a_acheter
                )
                db.add(item)

            db.commit()
        else:
            # ─── Stock suffisant : retirer de la liste ───
            if existing:
                db.delete(existing)
                db.commit()


class ListeCoursesService:
    """Service pour gérer la liste de courses"""

    @staticmethod
    def get_liste_courses(db: Session, commerce_id: Optional[int] = None,
                          achete: Optional[bool] = False) -> List[models.ListeCourses]:
        query = db.query(models.ListeCourses).filter(models.ListeCourses.achete == achete)

        if commerce_id:
            query = query.join(models.Produit).filter(models.Produit.commerce_id == commerce_id)

        return query.all()

    @staticmethod
    def mark_as_bought(db: Session, item_id: int, quantite_achetee: Optional[float] = None) -> bool:
        item = db.query(models.ListeCourses).filter(models.ListeCourses.id == item_id).first()
        if not item:
            return False

        item.achete = True
        item.date_achat = datetime.utcnow()

        quantite = quantite_achetee or item.quantite_demandee
        ProduitService.add_stock(db, item.produit_id, quantite, "achat",
                                 f"Achat depuis liste de courses")

        db.commit()
        return True

    @staticmethod
    def remove_from_liste(db: Session, item_id: int) -> bool:
        item = db.query(models.ListeCourses).filter(models.ListeCourses.id == item_id).first()
        if not item:
            return False

        db.delete(item)
        db.commit()
        return True