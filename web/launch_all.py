# launch_all.py
import subprocess
import sys
import os
import time
import threading
import webbrowser

def launch_server():
    """Lance le serveur principal"""
    os.system('start cmd /k "python server/server.py"')
    time.sleep(2)

def launch_web_client():
    """Lance le serveur web client"""
    os.system('start cmd /k "python web/client_web.py"')
    time.sleep(1)

def launch_cuisine():
    """Lance l'application cuisine"""
    os.system('start cmd /k "python client_apps/cuisine.py"')

def launch_bar():
    """Lance l'application bar"""
    os.system('start cmd /k "python client_apps/bar.py"')

def launch_caisse():
    """Lance l'application caisse"""
    os.system('start cmd /k "python client_apps/caisse.py"')

def launch_admin():
    """Lance l'application admin"""
    os.system('start cmd /k "python client_apps/admin.py"')

def generate_qr_codes():
    """Génère les QR codes"""
    from qr.generate_qr import generate_all_qr
    from config import Config
    generate_all_qr(Config.SERVER_URL)
    print("✓ QR codes générés")

def main():
    print("=" * 50)
    print("🏪 RESTAURANT SYSTEM - LAUNCHER")
    print("=" * 50)
    
    # Générer les QR codes
    print("\n📱 Génération des QR codes...")
    generate_qr_codes()
    
    # Choix du mode
    print("\nQue voulez-vous lancer ?")
    print("1. Serveur uniquement")
    print("2. Serveur + Applications (Cuisine, Bar, Caisse, Admin)")
    print("3. Tout (serveur + web + applications)")
    print("4. Applications clientes uniquement")
    
    choice = input("\nVotre choix (1-4): ")
    
    if choice == "1":
        print("\n🚀 Lancement du serveur...")
        launch_server()
        
    elif choice == "2":
        print("\n🚀 Lancement du serveur...")
        launch_server()
        time.sleep(3)
        print("🚀 Lancement des applications...")
        launch_cuisine()
        time.sleep(1)
        launch_bar()
        time.sleep(1)
        launch_caisse()
        time.sleep(1)
        launch_admin()
        
    elif choice == "3":
        print("\n🚀 Lancement du serveur principal...")
        launch_server()
        time.sleep(3)
        print("🌐 Lancement du serveur web client...")
        launch_web_client()
        time.sleep(2)
        print("🚀 Lancement des applications...")
        launch_cuisine()
        time.sleep(1)
        launch_bar()
        time.sleep(1)
        launch_caisse()
        time.sleep(1)
        launch_admin()
        
        # Ouvrir dans le navigateur
        time.sleep(2)
        webbrowser.open("http://localhost:5001/table/1")
        
    elif choice == "4":
        print("\n🚀 Lancement des applications...")
        launch_cuisine()
        time.sleep(1)
        launch_bar()
        time.sleep(1)
        launch_caisse()
        time.sleep(1)
        launch_admin()
    
    print("\n✅ Système démarré !")
    print("\n📱 Accès client: http://localhost:5001/table/1")
    print("\n👤 Comptes:")
    print("   Admin: admin/admin123")
    print("   Cuisine: cuisine/cuisine123")
    print("   Bar: bar/bar123")
    print("   Caisse: caisse/caisse123")

if __name__ == '__main__':
    main()