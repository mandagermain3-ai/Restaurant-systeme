# client_apps/login.py
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
import sys
import os
from config import Config

class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f"{Config.RESTAURANT_NAME} - Login")
        self.setFixedSize(400, 500)
        
        # Style
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #ff6b35, stop:1 #ff5722);
            }
            QLabel {
                color: white;
                font-size: 14px;
            }
            QLineEdit {
                padding: 10px;
                border-radius: 5px;
                border: none;
                font-size: 14px;
            }
            QPushButton {
                background-color: white;
                color: #ff6b35;
                border: none;
                padding: 12px;
                border-radius: 5px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
            }
        """)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(20)
        
        # Logo / Titre
        title = QLabel(f"🍽️ {Config.RESTAURANT_NAME}")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 24px; font-weight: bold; margin: 30px 0;")
        layout.addWidget(title)
        
        # Formulaire
        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)
        form_layout.setSpacing(15)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Nom d'utilisateur")
        self.username_input.setStyleSheet("background: white;")
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Mot de passe")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setStyleSheet("background: white;")
        
        form_layout.addWidget(QLabel("👤 Utilisateur"))
        form_layout.addWidget(self.username_input)
        form_layout.addWidget(QLabel("🔒 Mot de passe"))
        form_layout.addWidget(self.password_input)
        
        layout.addWidget(form_widget)
        
        # Bouton login
        login_btn = QPushButton("SE CONNECTER")
        login_btn.clicked.connect(self.login)
        layout.addWidget(login_btn)
        
        # Info
        info_label = QLabel("Comptes par défaut:\nadmin / cuisine / bar / caisse")
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet("font-size: 12px; margin-top: 20px;")
        layout.addWidget(info_label)
        
        # Version
        version_label = QLabel("Version 1.0")
        version_label.setAlignment(Qt.AlignCenter)
        version_label.setStyleSheet("font-size: 10px; margin-top: 30px;")
        layout.addWidget(version_label)
    
    def login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        
        if username in Config.USERS and Config.USERS[username]['password'] == password:
            role = Config.USERS[username]['role']
            self.open_main_window(role, username)
        else:
            QMessageBox.critical(self, "Erreur", "Identifiants incorrects")
    
    def open_main_window(self, role, username):
        if role == 'cuisine':
            from client_apps.cuisine import CuisineWindow
            self.main_window = CuisineWindow(username)
        elif role == 'bar':
            from client_apps.bar import BarWindow
            self.main_window = BarWindow(username)
        elif role == 'caisse':
            from client_apps.caisse import CaisseWindow
            self.main_window = CaisseWindow(username)
        elif role == 'admin':
            from client_apps.admin import AdminWindow
            self.main_window = AdminWindow(username)
        else:
            return
        
        self.main_window.show()
        self.close()