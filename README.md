# Restaurant Systeme

README en français — guide complet pour installer, lancer, configurer et déployer l'application.

**Aperçu**

- Projet Python multi-modules (GUI desktop + serveur web).
- Desktop: PyQt5 (interfaces dans `client_apps/`).
- Backend: Flask (serveur dans `server/server.py`).
- Base de données: SQLite (`server/database.db`).
- QR & images: `qr/` et `assets/products/`.

**Structure principale**

- `main.py` — point d'entrée : lance le serveur Flask puis l'interface PyQt.
- `config.py` — paramètres globaux (ports, chemins, nom restaurant, option tunnel).
- `server/` — API et templates web.
- `client_apps/` — fenêtres PyQt (Admin, Bar, Cuisine, Caisse, Login).
- `qr/qr_templates/` — QR générés.
- `assets/products/` — images uploadées pour les produits.

**Prérequis**

- Python 3.11+ (développé et testé sous Python 3.13). 
- Git (optionnel).
- (Optionnel) Node/npm si vous choisissez `localtunnel` comme tunnel alternatif.

**Installer les dépendances**

Activez votre virtualenv et installez les dépendances :

```powershell
# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Si `Pillow` pose problème (erreur de wheel), installez la version binaire adaptée ou mettez à jour pip :

```powershell
python -m pip install --upgrade pip setuptools wheel
python -m pip install Pillow
```

**Configuration importante**

- Par défaut le serveur écoute sur le port `5000`. Vous pouvez ajuster `Config.SERVER_PORT` dans `config.py`.
- Pour rendre le service accessible via Internet (mobile data), activez le tunnel ngrok (voir section Tunnel).
- Nom du restaurant : `Config.RESTAURANT_NAME` dans `config.py`.
- Pour activer automatiquement le tunnel depuis `main.py`, définissez `Config.USE_TUNNEL = True` ou exportez la variable d'environnement `ENABLE_TUNNEL=1`.

**Lancer l'application (dev)**

```powershell
# depuis la racine du projet
.\.venv\Scripts\Activate.ps1
python main.py
```

- Cela lance le serveur Flask (en arrière-plan) puis ouvre l'interface PyQt.
- Pages client mobiles (exemple) : `http://127.0.0.1:5000/table/1` ou `http://<LAN_IP>:5000/table/1`.

**Accès Admin**

- Identifiants par défaut dans `config.py`:
  - utilisateur `admin` / mot de passe `admin123`
- L'Admin permet d'ajouter/modifier produits, uploader images (elles sont stockées dans `assets/products/`).

**Images produits**

- Endpoint d'upload : `POST /api/upload_image` (champ `image`).
- Produits retournés par `GET /api/products` contiennent `image` et `image_url` si une image est associée.
- L'interface client mobile affiche la miniature si `image_url` est présente.

**Génération / régénération des QR codes**

- `main.py` appelle `qr.generate_qr.generate_all_qr(Config.SERVER_URL)` au démarrage pour créer des QR pointant vers l'URL actuelle.
- Après avoir activé un tunnel ou modifié `Config.SERVER_URL`, relancez `main.py` pour régénérer les QR.
- Les QR sont sauvegardés dans `qr/qr_templates/`.

**Tunnel public (ngrok) — accès depuis mobile data**

Option recommandée pour tests rapides : ngrok.

1) Installez pyngrok (déjà listé dans `requirements.txt` si nécessaire) :

```powershell
python -m pip install pyngrok
```

2) Installez le binaire ngrok (manuel — téléchargé depuis https://ngrok.com/download) et enregistrez votre authtoken :

```powershell
# depuis le dossier contenant ngrok.exe
.\ngrok.exe authtoken <VOTRE_AUTHTOKEN>
```

3) Lancer l'app en activant le tunnel :

```powershell
$env:ENABLE_TUNNEL='1'
python main.py
```

- `main.py` tentera d'ouvrir un tunnel et affichera l'URL publique si réussi. Les QR seront régénérés vers cette URL publique.
- Si pyngrok ne parvient pas à télécharger le binaire automatiquement (erreur SSL), installez `ngrok.exe` manuellement et remettez-le dans le PATH.

Alternatives :
- Déployer l'application sur un service cloud (Railway/Render/Heroku) pour une solution production permanente.
- Redirection de port sur le routeur (nécessite configuration réseau et attention à la sécurité).

**Packaging (Windows exe)**

Exemple d'utilisation de PyInstaller :

```powershell
# depuis la racine du projet
.\.venv\Scripts\Activate.ps1
pyinstaller --noconfirm --onedir --windowed \
  --add-data "qr/qr_templates;qr/qr_templates" \
  --add-data "server/database.db;server" \
  main.py
```

- Vérifiez que `assets/` et `server/database.db` sont inclus dans le bundle final ou copiez-les manuellement dans le dossier `dist` après la build.
- Tester l'exécutable sur une autre machine pour s'assurer que les chemins et dépendances sont pris en charge.

**Déploiement cloud (option production)**

- Pour disponibilité permanente, déployez le dossier `server/` sur un service de type Heroku/Render/Railway. Vous devrez :
  - Ajouter un `Procfile` ou configuration de démarrage (ex: `gunicorn server.server:app`) selon la plateforme.
  - Gérer la persistance de fichiers (images) : préférez un stockage externe (S3) pour les assets en production.
  - Protéger les endpoints (auth, HTTPS, CORS correctement configuré).

**Dépannage rapide**

- Erreur Pillow wheel / compilation : mettre à jour `pip`, `setuptools`, `wheel`, et installer la version binaire de Pillow.
- pyngrok ne parvient pas à télécharger ngrok : installez `ngrok.exe` manuellement depuis le site et configurez l'authtoken.
- Images non visibles côté client : vérifier que `image_url` est présent dans la réponse `GET /api/products` et que `assets/products/<file>` est servi correctement.
- Problèmes base SQLite corrompue : si `server/database.db` est corrompu, supprimez-le (sauvegardez si besoin) et relancez `main.py` pour recréer la DB initiale.

**Fichiers importants**

- `main.py` — lance serveur + GUI
- `config.py` — configuration (ports, USERs, RESTAURANT_NAME, USE_TUNNEL)
- `server/server.py` — API, endpoints, templates
- `server/database.py` — wrapper SQLite, migrations
- `client_apps/admin.py` — UI pour upload images & gérer produits
- `qr/generate_qr.py` — génération de QR

**Contribuer / développement**

- Forkez / clonez le dépôt, créez une branche pour vos modifications.
- Respectez l'architecture: modifications serveur côté `server/`, GUI côté `client_apps/`.

---

Si vous voulez, je peux :
- Regénérer les QR maintenant vers une URL publique (si vous installez ngrok et me dites quand c'est prêt). 
- Préparer un guide de déploiement pour Railway/Render/Heroku.
- Ajouter un script d'automatisation pour inclure `assets/` et `server/database.db` dans la build PyInstaller.

