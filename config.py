# config.py
import os
import sys

# Configuration du système
class Config:
    # Serveur
    SERVER_HOST = '0.0.0.0'
    SERVER_PORT = 5000
    SERVER_URL = f'http://localhost:{SERVER_PORT}'
    
    # Base de données
    DB_PATH = os.path.join(os.path.dirname(__file__), 'server', 'database.db')
    
    # QR Codes
    QR_DIR = os.path.join(os.path.dirname(__file__), 'qr', 'qr_templates')
    
    # Impressions
    PRINTER_NAME = None  # None = imprimante par défaut
    
    # Rôles utilisateurs
    ROLES = {
        'admin': ['admin', 'cuisine', 'bar', 'caisse'],
        'cuisine': ['cuisine'],
        'bar': ['bar'],
        'caisse': ['caisse']
    }
    
    # Identifiants par défaut
    USERS = {
        'admin': {'password': 'admin123', 'role': 'admin'},
        'cuisine': {'password': 'cuisine123', 'role': 'cuisine'},
        'bar': {'password': 'bar123', 'role': 'bar'},
        'caisse': {'password': 'caisse123', 'role': 'caisse'}
    }
    
    # Nom du restaurant (affiché dans les fenêtres)
    RESTAURANT_NAME = 'Restaurant System'
    # Use a public tunnel (ngrok) so mobile users can access the site over mobile data
    # If True, main.py will attempt to open a tunnel and set SERVER_URL to the public URL
    USE_TUNNEL = False