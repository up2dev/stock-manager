import cv2
import numpy as np
from pyzbar import pyzbar
from PIL import Image
import io
from typing import Optional, List

class BarcodeService:
    """Service pour scanner et décoder les codes-barres"""
    
    @staticmethod
    def decode_barcode_from_bytes(image_bytes: bytes) -> Optional[str]:
        """
        Décode un code-barres depuis des bytes d'image
        Supporte: EAN13, EAN8, UPC-A, UPC-E, Code128, Code39, etc.
        """
        try:
            # Convertir bytes en image PIL
            image = Image.open(io.BytesIO(image_bytes))
            
            # Convertir en array numpy pour OpenCV
            img_array = np.array(image)
            
            # Convertir en niveaux de gris si nécessaire
            if len(img_array.shape) == 3:
                gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            else:
                gray = img_array
            
            # Détecter les codes-barres
            barcodes = pyzbar.decode(gray)
            
            if barcodes:
                # Retourner le premier code-barres trouvé
                barcode = barcodes[0]
                code_barre = barcode.data.decode('utf-8')
                return code_barre
            
            # Si rien trouvé, essayer avec amélioration du contraste
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(gray)
            barcodes = pyzbar.decode(enhanced)
            
            if barcodes:
                barcode = barcodes[0]
                code_barre = barcode.data.decode('utf-8')
                return code_barre
            
            return None
            
        except Exception as e:
            print(f"Erreur lors du scan du code-barres: {e}")
            return None
    
    @staticmethod
    def decode_all_barcodes(image_bytes: bytes) -> List[str]:
        """Décode tous les codes-barres présents dans une image"""
        try:
            image = Image.open(io.BytesIO(image_bytes))
            img_array = np.array(image)
            
            if len(img_array.shape) == 3:
                gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            else:
                gray = img_array
            
            barcodes = pyzbar.decode(gray)
            return [barcode.data.decode('utf-8') for barcode in barcodes]
            
        except Exception as e:
            print(f"Erreur lors du scan des codes-barres: {e}")
            return []
    
    @staticmethod
    def validate_ean13(code: str) -> bool:
        """Valide un code EAN13 avec checksum"""
        if not code or len(code) != 13 or not code.isdigit():
            return False
        
        # Calculer le checksum
        odd_sum = sum(int(code[i]) for i in range(0, 12, 2))
        even_sum = sum(int(code[i]) for i in range(1, 12, 2))
        checksum = (10 - ((odd_sum + even_sum * 3) % 10)) % 10
        
        return checksum == int(code[12])
