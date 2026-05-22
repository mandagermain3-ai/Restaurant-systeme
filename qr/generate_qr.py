# qr/generate_qr.py
import qrcode
from PIL import Image
import os

def generate_table_qr(table_id, server_url):
    """Génère un QR code pour une table"""
    # Créer le dossier si nécessaire
    qr_dir = os.path.join(os.path.dirname(__file__), 'qr_templates')
    os.makedirs(qr_dir, exist_ok=True)
    
    # URL pour la table
    url = f"{server_url}/table/{table_id}"
    
    # Générer le QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    
    # Créer l'image
    qr_image = qr.make_image(fill_color="black", back_color="white")
    
    # Sauvegarder
    filename = f"table_{table_id}.png"
    filepath = os.path.join(qr_dir, filename)
    qr_image.save(filepath)
    
    return filepath

def generate_all_qr(server_url):
    """Génère les QR codes pour toutes les tables"""
    qr_files = []
    for table_id in range(1, 11):
        filepath = generate_table_qr(table_id, server_url)
        qr_files.append(filepath)
    return qr_files

if __name__ == '__main__':
    # Test
    server_url = "http://localhost:5000"
    generate_all_qr(server_url)
    print("QR Codes générés avec succès!")