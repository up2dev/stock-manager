from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Commerce(Base):
    """Magasins où acheter les produits (Auchan, Lidl, Carrefour, etc.)"""
    __tablename__ = "commerces"
    
    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String, unique=True, nullable=False)
    couleur = Column(String, default="#3B82F6")
    produits = relationship("Produit", back_populates="commerce")

class Produit(Base):
    """Produits du stock avec gestion automatique des courses"""
    __tablename__ = "produits"
    
    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String, nullable=False, index=True)
    description = Column(String)
    code_barre = Column(String, unique=True, index=True)
    image_path = Column(String)
    quantite_actuelle = Column(Float, default=0)
    stock_minimum = Column(Float, default=1)
    unite = Column(String, default="unité")  # unité, kg, L, g, etc.
    commerce_id = Column(Integer, ForeignKey("commerces.id"), nullable=True)
    categorie = Column(String)
    prix_moyen = Column(Float, nullable=True)
    date_creation = Column(DateTime, default=datetime.utcnow)
    date_modification = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    actif = Column(Boolean, default=True)
    
    commerce = relationship("Commerce", back_populates="produits")
    mouvements = relationship("MouvementStock", back_populates="produit", cascade="all, delete-orphan")

class MouvementStock(Base):
    """Historique des mouvements de stock"""
    __tablename__ = "mouvements_stock"
    
    id = Column(Integer, primary_key=True, index=True)
    produit_id = Column(Integer, ForeignKey("produits.id"), nullable=False)
    quantite = Column(Float, nullable=False)  # positif = ajout, négatif = utilisation
    type_mouvement = Column(String)  # "achat", "utilisation", "ajustement", "inventaire"
    date = Column(DateTime, default=datetime.utcnow, index=True)
    commentaire = Column(String)
    
    produit = relationship("Produit", back_populates="mouvements")

class ListeCourses(Base):
    """Liste de courses générée automatiquement selon le stock minimum"""
    __tablename__ = "liste_courses"
    
    id = Column(Integer, primary_key=True, index=True)
    produit_id = Column(Integer, ForeignKey("produits.id"), nullable=False)
    quantite_demandee = Column(Float, nullable=False)
    achete = Column(Boolean, default=False)
    date_ajout = Column(DateTime, default=datetime.utcnow)
    date_achat = Column(DateTime, nullable=True)
    
    produit = relationship("Produit")
