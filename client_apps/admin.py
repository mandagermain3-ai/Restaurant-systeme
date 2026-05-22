# client_apps/admin.py
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import QPixmap, QImage
import requests
from client_apps.base_window import BaseWindow

class AdminWindow(BaseWindow):
    def __init__(self, username):
        super().__init__('admin', username)
        self.setWindowTitle("👨‍💼 ADMIN - Gestion du restaurant")
    
    def init_ui(self):
        super().init_ui()
        
        # Onglets
        tabs = QTabWidget()
        
        # Onglet Produits
        products_tab = QWidget()
        self.setup_products_tab(products_tab)
        tabs.addTab(products_tab, "🍽️ Gestion des produits")
        
        # Onglet Tables
        tables_tab = QWidget()
        self.setup_tables_tab(tables_tab)
        tabs.addTab(tables_tab, "🪑 Gestion des tables")
        
        # Onglet QR Codes
        qr_tab = QWidget()
        self.setup_qr_tab(qr_tab)
        tabs.addTab(qr_tab, "📱 QR Codes")
        
        self.main_layout.addWidget(tabs)
        
        self.refresh_products()
    
    def setup_products_tab(self, tab):
        layout = QVBoxLayout(tab)
        
        # Formulaire d'ajout
        form_group = QGroupBox("Ajouter un produit")
        form_layout = QGridLayout(form_group)
        
        self.name_input = QLineEdit()
        self.price_input = QDoubleSpinBox()
        self.price_input.setRange(0, 1000)
        self.price_input.setPrefix("€ ")
        self.category_combo = QComboBox()
        self.category_combo.addItems(["Plat", "Boisson", "Dessert", "Entrée"])
        self.type_combo = QComboBox()
        self.type_combo.addItems(["cuisine", "bar"])
        # Image chooser and preview
        self.image_choose_btn = QPushButton("Choisir une image")
        self.image_choose_btn.clicked.connect(self.choose_image)
        self.image_preview = QLabel()
        self.image_preview.setFixedSize(100, 100)
        self.image_preview.setStyleSheet("border: 1px solid #ddd; background: white;")
        
        form_layout.addWidget(QLabel("Nom:"), 0, 0)
        form_layout.addWidget(self.name_input, 0, 1)
        form_layout.addWidget(QLabel("Prix:"), 1, 0)
        form_layout.addWidget(self.price_input, 1, 1)
        form_layout.addWidget(QLabel("Catégorie:"), 2, 0)
        form_layout.addWidget(self.category_combo, 2, 1)
        form_layout.addWidget(QLabel("Type:"), 3, 0)
        form_layout.addWidget(self.type_combo, 3, 1)
        form_layout.addWidget(QLabel("Image:"), 4, 0)
        img_layout = QHBoxLayout()
        img_layout.addWidget(self.image_choose_btn)
        img_layout.addWidget(self.image_preview)
        form_layout.addLayout(img_layout, 4, 1)

        add_btn = QPushButton("➕ Ajouter")
        add_btn.clicked.connect(self.add_product)
        form_layout.addWidget(add_btn, 5, 0, 1, 2)
        
        layout.addWidget(form_group)
        
        # Liste des produits
        list_group = QGroupBox("Produits existants")
        list_layout = QVBoxLayout(list_group)
        
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(6)
        self.products_table.setHorizontalHeaderLabels(["ID", "Image", "Nom", "Prix", "Catégorie", "Actions"])
        self.products_table.horizontalHeader().setStretchLastSection(True)
        list_layout.addWidget(self.products_table)
        
        refresh_btn = QPushButton("🔄 Rafraîchir")
        refresh_btn.clicked.connect(self.refresh_products)
        list_layout.addWidget(refresh_btn)
        
        layout.addWidget(list_group)
    
    def setup_tables_tab(self, tab):
        layout = QVBoxLayout(tab)
        
        info_label = QLabel("Gestion des tables du restaurant")
        info_label.setStyleSheet("font-size: 14px; padding: 10px;")
        layout.addWidget(info_label)
        
        # Grille des tables
        tables_grid = QGridLayout()
        
        for i in range(1, 11):
            table_btn = QPushButton(f"Table {i}")
            table_btn.setStyleSheet("""
                QPushButton {
                    background-color: #4caf50;
                    color: white;
                    font-size: 16px;
                    padding: 20px;
                }
            """)
            table_btn.clicked.connect(lambda checked, t=i: self.manage_table(t))
            tables_grid.addWidget(table_btn, (i-1)//3, (i-1)%3)
        
        layout.addLayout(tables_grid)
    
    def setup_qr_tab(self, tab):
        layout = QVBoxLayout(tab)
        
        info_label = QLabel("Génération des QR Codes pour les tables")
        info_label.setStyleSheet("font-size: 14px; padding: 10px;")
        layout.addWidget(info_label)
        
        # Boutons pour générer les QR
        generate_all_btn = QPushButton("📱 Générer tous les QR Codes")
        generate_all_btn.clicked.connect(self.generate_all_qr)
        layout.addWidget(generate_all_btn)
        
        self.qr_output = QTextEdit()
        self.qr_output.setReadOnly(True)
        layout.addWidget(self.qr_output)
    
    def refresh_products(self):
        products = self.api_get('/api/products')
        if products:
            self.products_table.setRowCount(len(products))
            for i, product in enumerate(products):
                self.products_table.setItem(i, 0, QTableWidgetItem(str(product['id'])))
                # Image thumbnail
                img_label = QLabel()
                img_label.setFixedSize(64, 64)
                img_label.setAlignment(Qt.AlignCenter)
                if product.get('image_url'):
                    try:
                        r = requests.get(product['image_url'], timeout=5)
                        from PyQt5.QtGui import QPixmap, QImage
                        img = QImage()
                        img.loadFromData(r.content)
                        pix = QPixmap.fromImage(img).scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                        img_label.setPixmap(pix)
                    except Exception:
                        pass
                self.products_table.setCellWidget(i, 1, img_label)
                self.products_table.setItem(i, 2, QTableWidgetItem(product['name']))
                self.products_table.setItem(i, 3, QTableWidgetItem(f"{product['price']:.2f}€"))
                self.products_table.setItem(i, 4, QTableWidgetItem(product['category']))

                # Bouton supprimer
                delete_btn = QPushButton("🗑️ Supprimer")
                delete_btn.clicked.connect(lambda checked, p=product: self.delete_product(p['id']))
                self.products_table.setCellWidget(i, 5, delete_btn)
    
    def add_product(self):
        name = self.name_input.text()
        price = self.price_input.value()
        category = self.category_combo.currentText()
        type_ = self.type_combo.currentText()
        
        if not name:
            self.show_message("Erreur", "Veuillez entrer un nom")
            return
        # If an image was chosen, upload it first
        image_filename = None
        if hasattr(self, 'selected_image_path') and self.selected_image_path:
            try:
                files = {'image': open(self.selected_image_path, 'rb')}
                resp = requests.post(f"{self.server_url}/api/upload_image", files=files, timeout=10)
                if resp.status_code == 200:
                    image_filename = resp.json().get('filename')
            except Exception as e:
                self.show_message("Erreur", f"Échec upload image: {e}")
                return

        data = {'name': name, 'price': price, 'category': category, 'type': type_, 'image': image_filename}
        result = self.api_post('/api/products', data)
        
        if result and result.get('success'):
            self.show_message("Succès", "Produit ajouté")
            self.name_input.clear()
            self.price_input.setValue(0)
            self.selected_image_path = None
            self.image_preview.clear()
            self.refresh_products()
    
    def delete_product(self, product_id):
        reply = QMessageBox.question(self, "Confirmation", "Supprimer ce produit ?",
                                    QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                requests.delete(f"{self.server_url}/api/products/{product_id}")
                self.show_message("Succès", "Produit supprimé")
                self.refresh_products()
            except Exception as e:
                self.show_message("Erreur", str(e))
    
    def manage_table(self, table_id):
        self.show_message("Table", f"Gestion de la table {table_id}")
    
    def generate_all_qr(self):
        from qr.generate_qr import generate_table_qr
        import os
        from config import Config
        
        self.qr_output.clear()
        for i in range(1, 11):
            qr_path = generate_table_qr(i, Config.SERVER_URL)
            self.qr_output.append(f"✓ QR Table {i} généré: {qr_path}")
    
    def choose_image(self):
        from PyQt5.QtWidgets import QFileDialog
        path, _ = QFileDialog.getOpenFileName(self, "Choisir une image", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if path:
            self.selected_image_path = path
            pix = QPixmap(path).scaled(self.image_preview.width(), self.image_preview.height(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.image_preview.setPixmap(pix)