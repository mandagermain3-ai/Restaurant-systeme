# client_apps/cuisine.py
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from client_apps.base_window import BaseWindow

class CuisineWindow(BaseWindow):
    def __init__(self, username):
        super().__init__('cuisine', username)
        self.setWindowTitle("🍽️ CUISINE - Commandes à préparer")
    
    def init_ui(self):
        super().init_ui()
        
        # Layout principal
        layout = QHBoxLayout()
        
        # Liste des commandes
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        title = QLabel("🍳 COMMANDES À PRÉPARER")
        title.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        left_layout.addWidget(title)
        
        self.orders_list = QListWidget()
        self.orders_list.itemClicked.connect(self.on_order_clicked)
        left_layout.addWidget(self.orders_list)
        
        # Détails de la commande
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        right_layout.addWidget(QLabel("📋 DÉTAILS DE LA COMMANDE"))
        right_layout.addWidget(self.details_text)
        
        # Bouton compléter
        self.complete_btn = QPushButton("✅ MARQUER COMME TERMINÉ")
        self.complete_btn.clicked.connect(self.complete_order)
        self.complete_btn.setEnabled(False)
        right_layout.addWidget(self.complete_btn)
        
        layout.addWidget(left_widget, 2)
        layout.addWidget(right_widget, 1)
        
        self.main_layout.addLayout(layout)
        
        # Rafraîchir
        self.refresh_data()
    
    def refresh_data(self):
        orders = self.api_get('/api/orders/pending/cuisine')
        if orders:
            self.current_orders = orders
            self.orders_list.clear()
            for order in orders:
                item_text = f"📦 {order['order_number']} - {len(order['items'])} plat(s) - {order['created_at'][:19]}"
                self.orders_list.addItem(item_text)
    
    def on_order_clicked(self, item):
        index = self.orders_list.row(item)
        order = self.current_orders[index]
        
        details = f"""
        <h3>Commande: {order['order_number']}</h3>
        <p><strong>Heure:</strong> {order['created_at'][:19]}</p>
        <hr>
        <h4>Plats à préparer:</h4>
        <ul>
        """
        for item in order['items']:
            details += f"<li>{item['name']} x{item['quantity']}</li>"
        details += "</ul>"
        
        self.details_text.setHtml(details)
        self.current_pending_id = order['pending_id']
        self.complete_btn.setEnabled(True)
    
    def complete_order(self):
        if hasattr(self, 'current_pending_id'):
            result = self.api_post(f'/api/orders/complete/{self.current_pending_id}', {})
            if result and result.get('success'):
                self.show_message("Succès", "Commande marquée comme terminée")
                self.refresh_data()
                self.details_text.clear()
                self.complete_btn.setEnabled(False)