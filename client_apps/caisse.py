# client_apps/caisse.py
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
from client_apps.base_window import BaseWindow
from datetime import datetime
import sys
import os
from printer.print_ticket import print_ticket

class CaisseWindow(BaseWindow):
    def __init__(self, username):
        super().__init__('caisse', username)
        self.setWindowTitle("💰 CAISSE - Facturation")
        self.current_orders = []
    
    def init_ui(self):
        super().init_ui()
        
        # Layout principal
        layout = QHBoxLayout()
        
        # Liste des commandes à facturer
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        title = QLabel("📋 COMMANDES À FACTURER")
        title.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        left_layout.addWidget(title)
        
        self.orders_list = QListWidget()
        self.orders_list.itemClicked.connect(self.on_order_clicked)
        left_layout.addWidget(self.orders_list)
        
        # Bouton rafraîchir
        refresh_btn = QPushButton("🔄 Rafraîchir")
        refresh_btn.clicked.connect(self.refresh_data)
        left_layout.addWidget(refresh_btn)
        
        # Détails et facture
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        self.invoice_text = QTextEdit()
        self.invoice_text.setReadOnly(True)
        right_layout.addWidget(QLabel("🧾 FACTURE"))
        right_layout.addWidget(self.invoice_text)
        
        # Boutons
        btn_layout = QHBoxLayout()
        self.print_btn = QPushButton("🖨️ Imprimer")
        self.print_btn.clicked.connect(self.print_invoice)
        self.print_btn.setEnabled(False)
        
        self.validate_btn = QPushButton("✅ Valider le paiement")
        self.validate_btn.clicked.connect(self.validate_payment)
        self.validate_btn.setEnabled(False)
        
        btn_layout.addWidget(self.print_btn)
        btn_layout.addWidget(self.validate_btn)
        right_layout.addLayout(btn_layout)
        
        layout.addWidget(left_widget, 1)
        layout.addWidget(right_widget, 2)
        
        self.main_layout.addLayout(layout)
        
        self.refresh_data()
    
    def refresh_data(self):
        orders = self.api_get('/api/orders/billing')
        if orders:
            self.current_orders = orders
            self.orders_list.clear()
            for order in orders:
                item_text = f"📦 {order['order_number']} - {order['total']:.2f}€ - {order['created_at'][:19]}"
                self.orders_list.addItem(item_text)
    
    def on_order_clicked(self, item):
        index = self.orders_list.row(item)
        order = self.current_orders[index]
        
        invoice = f"""
        <div style="text-align: center;">
            <h2>🍽️ RESTAURANT SYSTEM</h2>
            <h3>FACTURE</h3>
            <p>Commande: {order['order_number']}</p>
            <p>Date: {datetime.now().strftime('%d/%m/%Y %H:%M')}</p>
            <hr>
        </div>
        <table style="width: 100%;">
        """
        
        for item in order['items']:
            invoice += f"""
            <tr>
                <td>{item['name']}</td>
                <td align="center">x{item['quantity']}</td>
                <td align="right">{item['price'] * item['quantity']:.2f}€</td>
            </tr>
            """
        
        invoice += f"""
        </table>
        <hr>
        <div style="text-align: right;">
            <p><strong>TOTAL: {order['total']:.2f}€</strong></p>
            <p>TVA incluse</p>
            <hr>
            <p>Merci de votre visite !</p>
            <p>À bientôt</p>
        </div>
        """
        
        self.invoice_text.setHtml(invoice)
        self.current_order = order
        self.print_btn.setEnabled(True)
        self.validate_btn.setEnabled(True)
    
    def print_invoice(self):
        if hasattr(self, 'current_order'):
            # Impression
            invoice_text = self.invoice_text.toPlainText()
            print_ticket(invoice_text)
            self.show_message("Impression", "Facture envoyée à l'imprimante")
    
    def validate_payment(self):
        if hasattr(self, 'current_order'):
            self.show_message("Paiement", f"Paiement validé pour {self.current_order['order_number']}")
            self.refresh_data()
            self.invoice_text.clear()
            self.print_btn.setEnabled(False)
            self.validate_btn.setEnabled(False)