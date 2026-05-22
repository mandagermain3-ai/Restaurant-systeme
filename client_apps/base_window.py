# client_apps/base_window.py
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
import sys
import os
from config import Config
import requests

class BaseWindow(QMainWindow):
    def __init__(self, user_role, username):
        super().__init__()
        self.user_role = user_role
        self.username = username
        self.server_url = Config.SERVER_URL
        self.init_ui()
        self.setup_timer()
    
    def init_ui(self):
        from config import Config
        self.setWindowTitle(f"{Config.RESTAURANT_NAME} - {self.user_role.upper()}")
        self.setGeometry(100, 100, 1200, 700)
        
        # Style moderne
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QPushButton {
                background-color: #ff6b35;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #ff5722;
            }
            QPushButton:pressed {
                background-color: #e64a19;
            }
            QTableWidget {
                background-color: white;
                alternate-background-color: #f9f9f9;
                gridline-color: #e0e0e0;
            }
            QHeaderView::section {
                background-color: #ff6b35;
                color: white;
                padding: 5px;
                border: none;
            }
            QListWidget {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 5px;
            }
            QListWidget::item {
                padding: 10px;
                border-bottom: 1px solid #eee;
            }
            QListWidget::item:selected {
                background-color: #ff6b35;
                color: white;
            }
        """)
        
        # Menu bar
        menubar = self.menuBar()
        file_menu = menubar.addMenu('&Fichier')
        
        logout_action = QAction('Déconnexion', self)
        logout_action.triggered.connect(self.logout)
        file_menu.addAction(logout_action)
        
        exit_action = QAction('Quitter', self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Status bar
        self.statusBar().showMessage(f"Connecté en tant que: {self.username} ({self.user_role})")
        
        # Layout principal
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.main_layout = QVBoxLayout(central_widget)
    
    def setup_timer(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh_data)
        self.timer.start(5000)  # Refresh toutes les 5 secondes
    
    def refresh_data(self):
        pass  # À surcharger
    
    def logout(self):
        self.close()
        from client_apps.login import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()
    
    def show_message(self, title, message, icon=QMessageBox.Information):
        msg = QMessageBox(self)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setIcon(icon)
        msg.exec_()
    
    def api_get(self, endpoint):
        try:
            response = requests.get(f"{self.server_url}{endpoint}", timeout=5)
            return response.json()
        except Exception as e:
            self.show_message("Erreur", f"Erreur de connexion: {str(e)}", QMessageBox.Critical)
            return None
    
    def api_post(self, endpoint, data):
        try:
            response = requests.post(f"{self.server_url}{endpoint}", json=data, timeout=5)
            return response.json()
        except Exception as e:
            self.show_message("Erreur", f"Erreur de connexion: {str(e)}", QMessageBox.Critical)
            return None