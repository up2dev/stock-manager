from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


# -----------------------------
# Commerces
# -----------------------------
class CommerceBase(BaseModel):
    nom: str
    couleur: Optional[str] = "#3B82F6"


class CommerceCreate(CommerceBase):
    pass


class Commerce(CommerceBase):
    id: int

    class Config:
        from_attributes = True


# -----------------------------
# Produits
# -----------------------------
class ProduitBase(BaseModel):
    nom: str
    description: Optional[str] = None
    code_barre: Optional[str] = None
    quantite_actuelle: float = 0
    stock_minimum: float = 1
    unite: str = "unité"
    commerce_id: Optional[int] = None
    categorie: Optional[str] = None
    prix_moyen: Optional[float] = None
    actif: bool = True

    @field_validator("code_barre", mode="before")
    @classmethod
    def empty_string_to_none(cls, v):
        if v == "":
            return None
        return v


class ProduitCreate(ProduitBase):
    pass


class ProduitUpdate(BaseModel):
    nom: Optional[str] = None
    description: Optional[str] = None
    code_barre: Optional[str] = None
    quantite_actuelle: Optional[float] = None
    stock_minimum: Optional[float] = None
    unite: Optional[str] = None
    commerce_id: Optional[int] = None
    categorie: Optional[str] = None
    prix_moyen: Optional[float] = None
    actif: Optional[bool] = None

    @field_validator("code_barre", mode="before")
    @classmethod
    def empty_string_to_none(cls, v):
        if v == "":
            return None
        return v


class Produit(ProduitBase):
    id: int
    image_path: Optional[str] = None
    date_creation: datetime
    date_modification: datetime
    commerce: Optional[Commerce] = None

    class Config:
        from_attributes = True


# -----------------------------
# Mouvements de stock
# -----------------------------
class MouvementStockCreate(BaseModel):
    produit_id: int
    quantite: float
    type_mouvement: str = Field(
        ..., description="achat, utilisation, ajustement, inventaire"
    )
    commentaire: Optional[str] = None


class MouvementStock(MouvementStockCreate):
    id: int
    date: datetime

    class Config:
        from_attributes = True


# -----------------------------
# Liste de courses
# -----------------------------
class ListeCoursesItem(BaseModel):
    id: int
    produit_id: int
    quantite_demandee: float
    achete: bool
    date_ajout: datetime
    date_achat: Optional[datetime] = None
    produit: Produit

    class Config:
        from_attributes = True


class ListeCoursesUpdate(BaseModel):
    achete: bool
    quantite_demandee: Optional[float] = None


# -----------------------------
# Scan code barre
# -----------------------------
class BarcodeScanResponse(BaseModel):
    success: bool
    code_barre: Optional[str] = None
    produit: Optional[Produit] = None
    message: str
