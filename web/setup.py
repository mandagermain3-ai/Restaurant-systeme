# setup.py
import os
import sys
import subprocess
import platform

def install_dependencies():
    """Installe les dépendances Python"""
    print("📦 Installation des dépendances...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def create_directories():
    """Crée les dossiers nécessaires"""
    directories = [
        'server',
        'client_apps',
        'qr',
        'qr/qr_templates',
        'printer',
        'web',
        'logs'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Dossier créé: {directory}")

def create_shortcuts():
    """Crée des raccourcis sur le bureau (Windows)"""
    if platform.system() == "Windows":
        import winshell
        from pathlib import Path
        
        desktop = winshell.desktop()
        
        # Raccourci serveur
        with open(os.path.join(desktop, "Restaurant_Server.bat"), "w") as f:
            f.write(f'@echo off\ncd "{os.getcwd()}"\npython server/server.py\npause')
        
        # Raccourci cuisine
        with open(os.path.join(desktop, "Restaurant_Cuisine.bat"), "w") as f:
            f.write(f'@echo off\ncd "{os.getcwd()}"\npython client_apps/cuisine.py\npause')
        
        # Raccourci bar
        with open(os.path.join(desktop, "Restaurant_Bar.bat"), "w") as f:
            f.write(f'@echo off\ncd "{os.getcwd()}"\npython client_apps/bar.py\npause')
        
        # Raccourci caisse
        with open(os.path.join(desktop, "Restaurant_Caisse.bat"), "w") as f:
            f.write(f'@echo off\ncd "{os.getcwd()}"\npython client_apps/caisse.py\npause')
        
        # Raccourci admin
        with open(os.path.join(desktop, "Restaurant_Admin.bat"), "w") as f:
            f.write(f'@echo off\ncd "{os.getcwd()}"\npython client_apps/admin.py\npause')
        
        print("✓ Raccourcis créés sur le bureau")

def main():
    print("=" * 60)
    print("🏪 RESTAURANT SYSTEM - INSTALLATION")
    print("=" * 60)
    
    # Création des dossiers
    print("\n📁 Création de la structure...")
    create_directories()
    
    # Installation des dépendances
    print("\n📦 Installation des dépendances...")
    install_dependencies()
    
    # Création des raccourcis
    print("\n🔗 Création des raccourcis...")
    create_shortcuts()
    
    # Génération des QR codes
    print("\n📱 Génération des QR codes...")
    os.system("python qr/generate_qr.py")
    
    print("\n" + "=" * 60)
    print("✅ INSTALLATION TERMINÉE !")
    print("=" * 60)
    print("\nPour démarrer le système:")
    print("1. Lancez 'Restaurant_Server.bat' sur le serveur")
    print("2. Lancez les applications sur les postes clients")
    print("\nOu utilisez 'python launch_all.py' pour tout lancer")
    print("\n📱 Accès client: http://IP_SERVEUR:5001/table/1")

if __name__ == '__main__':
    main()