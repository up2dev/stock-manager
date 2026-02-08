"""
Script d'initialisation de la base de données avec des données d'exemple
Pour un ménage de 2 adultes et 4 enfants
"""

from database import SessionLocal, init_db
from models import Commerce, Produit

def init_sample_data():
    """Initialise la base avec des données d'exemple"""
    
    # Initialiser la base
    init_db()
    db = SessionLocal()
    
    try:
        # Vérifier si des commerces existent déjà
        if db.query(Commerce).count() > 0:
            print("La base contient déjà des données. Abandon.")
            return
        
        # Créer des commerces
        commerces_data = [
            {"nom": "Auchan", "couleur": "#E31E24"},
            {"nom": "Lidl", "couleur": "#0050AA"},
            {"nom": "Carrefour", "couleur": "#0066B3"},
            {"nom": "Intermarché", "couleur": "#EC6608"},
            {"nom": "Bio c'Bon", "couleur": "#7CB342"},
        ]
        
        commerces = {}
        for commerce_data in commerces_data:
            commerce = Commerce(**commerce_data)
            db.add(commerce)
            db.flush()
            commerces[commerce_data["nom"]] = commerce
            print(f"✓ Commerce créé: {commerce.nom}")
        
        # Créer des produits de base pour un ménage avec 4 enfants
        produits_data = [
            # Produits laitiers
            {"nom": "Lait demi-écrémé", "categorie": "Produits laitiers", "unite": "L", 
             "stock_minimum": 4, "quantite_actuelle": 6, "commerce": "Lidl"},
            {"nom": "Yaourts nature", "categorie": "Produits laitiers", "unite": "pack", 
             "stock_minimum": 2, "quantite_actuelle": 3, "commerce": "Lidl"},
            {"nom": "Beurre", "categorie": "Produits laitiers", "unite": "plaquette", 
             "stock_minimum": 2, "quantite_actuelle": 1, "commerce": "Auchan"},
            {"nom": "Fromage râpé", "categorie": "Produits laitiers", "unite": "paquet", 
             "stock_minimum": 2, "quantite_actuelle": 2, "commerce": "Lidl"},
            
            # Féculents
            {"nom": "Pâtes", "categorie": "Féculents", "unite": "paquet", 
             "stock_minimum": 4, "quantite_actuelle": 2, "commerce": "Lidl"},
            {"nom": "Riz", "categorie": "Féculents", "unite": "kg", 
             "stock_minimum": 2, "quantite_actuelle": 1, "commerce": "Auchan"},
            {"nom": "Pain de mie", "categorie": "Féculents", "unite": "paquet", 
             "stock_minimum": 2, "quantite_actuelle": 0, "commerce": "Carrefour"},
            {"nom": "Céréales petit-déjeuner", "categorie": "Petit-déjeuner", "unite": "boîte", 
             "stock_minimum": 2, "quantite_actuelle": 1, "commerce": "Lidl"},
            
            # Conserves
            {"nom": "Sauce tomate", "categorie": "Conserves", "unite": "boîte", 
             "stock_minimum": 3, "quantite_actuelle": 2, "commerce": "Lidl"},
            {"nom": "Thon en boîte", "categorie": "Conserves", "unite": "boîte", 
             "stock_minimum": 4, "quantite_actuelle": 3, "commerce": "Auchan"},
            {"nom": "Haricots verts", "categorie": "Conserves", "unite": "boîte", 
             "stock_minimum": 2, "quantite_actuelle": 2, "commerce": "Lidl"},
            
            # Viande/Poisson
            {"nom": "Nuggets de poulet", "categorie": "Surgelés", "unite": "paquet", 
             "stock_minimum": 2, "quantite_actuelle": 1, "commerce": "Lidl"},
            {"nom": "Steak haché", "categorie": "Viande", "unite": "barquette", 
             "stock_minimum": 1, "quantite_actuelle": 0, "commerce": "Carrefour"},
            
            # Fruits et légumes
            {"nom": "Pommes", "categorie": "Fruits", "unite": "kg", 
             "stock_minimum": 2, "quantite_actuelle": 1, "commerce": "Auchan"},
            {"nom": "Bananes", "categorie": "Fruits", "unite": "kg", 
             "stock_minimum": 2, "quantite_actuelle": 0, "commerce": "Auchan"},
            {"nom": "Carottes", "categorie": "Légumes", "unite": "kg", 
             "stock_minimum": 1, "quantite_actuelle": 1, "commerce": "Lidl"},
            {"nom": "Compote pomme", "categorie": "Fruits", "unite": "pack", 
             "stock_minimum": 3, "quantite_actuelle": 1, "commerce": "Lidl"},
            
            # Boissons
            {"nom": "Jus d'orange", "categorie": "Boissons", "unite": "L", 
             "stock_minimum": 2, "quantite_actuelle": 1, "commerce": "Lidl"},
            {"nom": "Eau", "categorie": "Boissons", "unite": "pack", 
             "stock_minimum": 1, "quantite_actuelle": 0, "commerce": "Auchan"},
            
            # Hygiène/Entretien
            {"nom": "Couches bébé", "categorie": "Hygiène", "unite": "paquet", 
             "stock_minimum": 1, "quantite_actuelle": 0, "commerce": "Auchan"},
            {"nom": "Lessive liquide", "categorie": "Entretien", "unite": "bidon", 
             "stock_minimum": 1, "quantite_actuelle": 1, "commerce": "Lidl"},
            {"nom": "Liquide vaisselle", "categorie": "Entretien", "unite": "flacon", 
             "stock_minimum": 1, "quantite_actuelle": 0, "commerce": "Lidl"},
            {"nom": "Papier toilette", "categorie": "Hygiène", "unite": "pack", 
             "stock_minimum": 1, "quantite_actuelle": 2, "commerce": "Auchan"},
            
            # Goûter enfants
            {"nom": "Biscuits goûter", "categorie": "Goûter", "unite": "paquet", 
             "stock_minimum": 3, "quantite_actuelle": 1, "commerce": "Lidl"},
            {"nom": "Gâteaux LU", "categorie": "Goûter", "unite": "paquet", 
             "stock_minimum": 2, "quantite_actuelle": 0, "commerce": "Carrefour"},
            {"nom": "Chocolat en poudre", "categorie": "Petit-déjeuner", "unite": "boîte", 
             "stock_minimum": 1, "quantite_actuelle": 1, "commerce": "Lidl"},
        ]
        
        for produit_data in produits_data:
            commerce_nom = produit_data.pop("commerce")
            produit_data["commerce_id"] = commerces[commerce_nom].id
            produit = Produit(**produit_data)
            db.add(produit)
            print(f"✓ Produit créé: {produit.nom}")
        
        db.commit()
        print(f"\n✅ Base de données initialisée avec {len(produits_data)} produits et {len(commerces_data)} commerces")
        print("\n📊 Statistiques:")
        print(f"   - Produits en stock suffisant: {sum(1 for p in produits_data if p['quantite_actuelle'] >= p['stock_minimum'])}")
        print(f"   - Produits à racheter: {sum(1 for p in produits_data if p['quantite_actuelle'] < p['stock_minimum'])}")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_sample_data()
