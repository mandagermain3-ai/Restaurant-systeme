# main.py
import sys
import os
import subprocess
import threading
import time
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer
from PyQt5.QtGui import QIcon
from PIL import Image, ImageDraw, ImageFont
import os
from config import Config

# Ajouter le chemin
sys.path.insert(0, os.path.dirname(__file__))

def start_server():
    """Démarre le serveur Flask dans un thread séparé"""
    from server.server import run_server
    run_server()

def main():
    """Point d'entrée principal"""
    # Démarrer le serveur
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    
    # Attendre que le serveur démarre
    time.sleep(2)
    # Detect local LAN IP and set SERVER_URL so QR codes point to reachable address
    try:
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
        finally:
            s.close()
    except Exception:
        local_ip = '127.0.0.1'

    Config.SERVER_URL = f'http://{local_ip}:{Config.SERVER_PORT}'
    # Optionally open a public tunnel (ngrok) so mobile users on mobile data can access the site
    use_tunnel_env = os.environ.get('ENABLE_TUNNEL')
    if getattr(Config, 'USE_TUNNEL', False) or (use_tunnel_env and use_tunnel_env.lower() in ('1', 'true', 'yes')):
        try:
            from pyngrok import ngrok, conf as _conf
            # optional: read NGROK_AUTHTOKEN from env to avoid interactive auth
            ngrok_token = os.environ.get('NGROK_AUTHTOKEN')
            if ngrok_token:
                cfg = _conf.PyngrokConfig(auth_token=ngrok_token)
                public_tunnel = ngrok.connect(Config.SERVER_PORT, "http", pyngrok_config=cfg)
            else:
                public_tunnel = ngrok.connect(Config.SERVER_PORT, "http")
            public_url = public_tunnel.public_url
            Config.SERVER_URL = public_url
            print('Opened ngrok tunnel:', public_url)
        except Exception as e:
            print('Could not open ngrok tunnel:', e)
    # Regenerate QR codes with the correct URL so mobile devices can reach the server
    try:
        from qr.generate_qr import generate_all_qr
        generate_all_qr(Config.SERVER_URL)
    except Exception:
        pass
    
    # Lancer l'application PyQt
    # Ensure an application icon exists (generate simple one if needed)
    assets_dir = os.path.join(os.path.dirname(__file__), 'assets')
    os.makedirs(assets_dir, exist_ok=True)
    icon_path = os.path.join(assets_dir, 'icon.png')
    if not os.path.exists(icon_path):
        # create a simple icon with restaurant initials
        img = Image.new('RGBA', (128, 128), (255, 107, 53, 255))
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.load_default()
        except Exception:
            font = None
        text = ''.join([w[0].upper() for w in Config.RESTAURANT_NAME.split()][:2])
        try:
            bbox = draw.textbbox((0, 0), text, font=font)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
        except Exception:
            w, h = (len(text) * 10, 16)
        draw.text(((128-w)/2, (128-h)/2), text, fill='white', font=font)
        img.save(icon_path)

    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(icon_path))
    
    from client_apps.login import LoginWindow
    login_window = LoginWindow()
    login_window.show()
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()