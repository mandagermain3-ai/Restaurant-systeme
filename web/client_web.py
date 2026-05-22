# web/client_web.py
from flask import Flask, render_template_string, request, jsonify
from flask_cors import CORS
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import Config
import requests

app = Flask(__name__)
CORS(app)

# Template HTML complet pour le client mobile
CLIENT_TEMPLATE = '''
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=yes">
    <title>Menu Restaurant - Table {{ table_id }}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: #f8f9fa;
            padding-bottom: 80px;
        }

        /* Header */
        .header {
            background: linear-gradient(135deg, #ff6b35 0%, #ff5722 100%);
            color: white;
            padding: 20px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .header h1 {
            font-size: 24px;
            margin-bottom: 5px;
        }

        .table-badge {
            background: rgba(255,255,255,0.2);
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 14px;
            margin-top: 10px;
        }

        /* Categories */
        .categories {
            display: flex;
            overflow-x: auto;
            padding: 15px;
            background: white;
            gap: 10px;
            position: sticky;
            top: 0;
            z-index: 10;
            box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        }

        .category-btn {
            padding: 8px 20px;
            background: #f0f0f0;
            border: none;
            border-radius: 25px;
            font-size: 14px;
            white-space: nowrap;
            cursor: pointer;
            transition: all 0.3s;
        }

        .category-btn.active {
            background: #ff6b35;
            color: white;
        }

        /* Menu */
        .menu-container {
            padding: 15px;
        }

        .category-section {
            margin-bottom: 25px;
        }

        .category-title {
            font-size: 20px;
            font-weight: bold;
            color: #333;
            margin-bottom: 15px;
            padding-left: 10px;
            border-left: 4px solid #ff6b35;
        }

        .product-card {
            background: white;
            border-radius: 12px;
            padding: 15px;
            margin-bottom: 12px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
            transition: transform 0.2s;
        }

        .product-card:active {
            transform: scale(0.98);
        }

        .product-info h3 {
            color: #333;
            font-size: 16px;
            margin-bottom: 5px;
        }

        .product-info p {
            color: #666;
            font-size: 12px;
        }

        .product-price {
            font-size: 18px;
            font-weight: bold;
            color: #ff6b35;
        }

        .add-btn {
            background: #ff6b35;
            color: white;
            border: none;
            width: 36px;
            height: 36px;
            border-radius: 50%;
            font-size: 20px;
            cursor: pointer;
            transition: all 0.2s;
            box-shadow: 0 2px 5px rgba(0,0,0,0.2);
        }

        .add-btn:active {
            transform: scale(0.9);
        }

        /* Panier flottant */
        .cart-floating {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: #ff6b35;
            color: white;
            width: 60px;
            height: 60px;
            border-radius: 50%;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            z-index: 100;
            transition: all 0.3s;
        }

        .cart-floating span:first-child {
            font-size: 24px;
        }

        .cart-count {
            background: white;
            color: #ff6b35;
            border-radius: 50%;
            width: 22px;
            height: 22px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 12px;
            font-weight: bold;
            position: absolute;
            top: -5px;
            right: -5px;
        }

        /* Modal panier */
        .modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.5);
            z-index: 200;
            justify-content: center;
            align-items: flex-end;
        }

        .modal.show {
            display: flex;
        }

        .modal-content {
            background: white;
            width: 100%;
            max-height: 80%;
            border-radius: 20px 20px 0 0;
            overflow: hidden;
            animation: slideUp 0.3s ease;
        }

        @keyframes slideUp {
            from {
                transform: translateY(100%);
            }
            to {
                transform: translateY(0);
            }
        }

        .modal-header {
            background: #ff6b35;
            color: white;
            padding: 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .modal-body {
            padding: 20px;
            max-height: 60vh;
            overflow-y: auto;
        }

        .cart-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 12px;
            border-bottom: 1px solid #eee;
        }

        .cart-item-info {
            flex: 1;
        }

        .cart-item-controls {
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .cart-qty-btn {
            background: #f0f0f0;
            border: none;
            width: 30px;
            height: 30px;
            border-radius: 50%;
            font-size: 16px;
            cursor: pointer;
        }

        .cart-total {
            padding: 20px;
            background: #f8f9fa;
            font-size: 20px;
            font-weight: bold;
            display: flex;
            justify-content: space-between;
        }

        .validate-btn {
            background: #4caf50;
            color: white;
            border: none;
            padding: 15px;
            width: 100%;
            font-size: 18px;
            font-weight: bold;
            cursor: pointer;
            transition: background 0.3s;
        }

        .validate-btn:active {
            background: #45a049;
        }

        .close-modal {
            background: none;
            border: none;
            color: white;
            font-size: 24px;
            cursor: pointer;
        }

        /* Notifications */
        .notification {
            position: fixed;
            top: 20px;
            left: 50%;
            transform: translateX(-50%);
            background: #4caf50;
            color: white;
            padding: 12px 24px;
            border-radius: 25px;
            z-index: 300;
            animation: fadeInOut 2s ease;
        }

        @keyframes fadeInOut {
            0% { opacity: 0; transform: translateX(-50%) translateY(-20px); }
            15% { opacity: 1; transform: translateX(-50%) translateY(0); }
            85% { opacity: 1; transform: translateX(-50%) translateY(0); }
            100% { opacity: 0; transform: translateX(-50%) translateY(-20px); }
        }

        /* Loading */
        .loading {
            text-align: center;
            padding: 40px;
            color: #666;
        }

        .spinner {
            border: 3px solid #f3f3f3;
            border-top: 3px solid #ff6b35;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🍽️ Le Restaurant</h1>
        <div class="table-badge">Table {{ table_id }}</div>
    </div>

    <div class="categories" id="categories"></div>

    <div class="menu-container" id="menu-container">
        <div class="loading">
            <div class="spinner"></div>
            Chargement du menu...
        </div>
    </div>

    <div class="cart-floating" id="cart-floating" onclick="openCart()">
        <span>🛒</span>
        <span class="cart-count" id="cart-count">0</span>
    </div>

    <div class="modal" id="cart-modal">
        <div class="modal-content">
            <div class="modal-header">
                <h3>Votre commande</h3>
                <button class="close-modal" onclick="closeCart()">&times;</button>
            </div>
            <div class="modal-body" id="cart-items"></div>
            <div class="cart-total">
                <span>Total</span>
                <span id="modal-total">0.00 €</span>
            </div>
            <button class="validate-btn" onclick="validateOrder()">✅ Valider la commande</button>
        </div>
    </div>

    <script>
        let cart = [];
        let products = [];
        let serverUrl = '{{ server_url }}';

        // Charger le menu
        async function loadMenu() {
            try {
                const response = await fetch(serverUrl + '/api/products');
                products = await response.json();
                displayMenu();
                setupCategories();
            } catch (error) {
                document.getElementById('menu-container').innerHTML = '<div class="loading">❌ Erreur de chargement</div>';
            }
        }

        // Afficher le menu
        function displayMenu() {
            const container = document.getElementById('menu-container');
            const categories = [...new Set(products.map(p => p.category))];
            
            let html = '';
            categories.forEach(category => {
                const categoryProducts = products.filter(p => p.category === category && p.available);
                if (categoryProducts.length > 0) {
                    html += `
                        <div class="category-section" data-category="${category}">
                            <div class="category-title">${category}</div>
                            ${categoryProducts.map(product => `
                                <div class="product-card">
                                    <div class="product-info">
                                        <h3>${escapeHtml(product.name)}</h3>
                                        <p>${product.category}</p>
                                    </div>
                                    <div>
                                        <span class="product-price">${product.price.toFixed(2)} €</span>
                                        <button class="add-btn" onclick="addToCart(${product.id})">+</button>
                                    </div>
                                </div>
                            `).join('')}
                        </div>
                    `;
                }
            });
            container.innerHTML = html;
        }

        // Setup catégories filtres
        function setupCategories() {
            const categories = [...new Set(products.map(p => p.category))];
            const categoriesDiv = document.getElementById('categories');
            
            let html = '<button class="category-btn active" onclick="filterCategory(\'all\')">Tous</button>';
            categories.forEach(category => {
                html += `<button class="category-btn" onclick="filterCategory('${category}')">${category}</button>`;
            });
            categoriesDiv.innerHTML = html;
        }

        // Filtre par catégorie
        function filterCategory(category) {
            const sections = document.querySelectorAll('.category-section');
            const buttons = document.querySelectorAll('.category-btn');
            
            buttons.forEach(btn => btn.classList.remove('active'));
            event.target.classList.add('active');
            
            if (category === 'all') {
                sections.forEach(section => section.style.display = 'block');
            } else {
                sections.forEach(section => {
                    if (section.dataset.category === category) {
                        section.style.display = 'block';
                    } else {
                        section.style.display = 'none';
                    }
                });
            }
        }

        // Ajouter au panier
        function addToCart(productId) {
            const product = products.find(p => p.id === productId);
            const existingItem = cart.find(item => item.id === productId);
            
            if (existingItem) {
                existingItem.quantity++;
            } else {
                cart.push({
                    id: product.id,
                    name: product.name,
                    price: product.price,
                    quantity: 1,
                    type: product.type
                });
            }
            
            updateCartUI();
            showNotification(`➕ ${product.name} ajouté`);
        }

        // Mettre à jour l'UI du panier
        function updateCartUI() {
            const cartCount = cart.reduce((sum, item) => sum + item.quantity, 0);
            document.getElementById('cart-count').textContent = cartCount;
            
            if (cartCount > 0) {
                document.getElementById('cart-floating').style.display = 'flex';
            }
        }

        // Ouvrir le panier
        function openCart() {
            if (cart.length === 0) return;
            
            const modal = document.getElementById('cart-modal');
            const cartItemsDiv = document.getElementById('cart-items');
            let total = 0;
            
            let html = '';
            cart.forEach((item, index) => {
                const itemTotal = item.price * item.quantity;
                total += itemTotal;
                html += `
                    <div class="cart-item">
                        <div class="cart-item-info">
                            <strong>${escapeHtml(item.name)}</strong><br>
                            <small>${item.price.toFixed(2)} € x ${item.quantity}</small>
                        </div>
                        <div class="cart-item-controls">
                            <button class="cart-qty-btn" onclick="updateQuantity(${index}, -1)">-</button>
                            <span>${item.quantity}</span>
                            <button class="cart-qty-btn" onclick="updateQuantity(${index}, 1)">+</button>
                            <button class="cart-qty-btn" onclick="removeItem(${index})" style="background:#ff4444;color:white;">🗑️</button>
                        </div>
                    </div>
                `;
            });
            
            cartItemsDiv.innerHTML = html;
            document.getElementById('modal-total').textContent = total.toFixed(2) + ' €';
            modal.classList.add('show');
        }

        // Fermer le panier
        function closeCart() {
            document.getElementById('cart-modal').classList.remove('show');
        }

        // Modifier quantité
        function updateQuantity(index, delta) {
            if (cart[index].quantity + delta > 0) {
                cart[index].quantity += delta;
                openCart(); // Rafraîchir l'affichage
                updateCartUI();
            }
        }

        // Supprimer un item
        function removeItem(index) {
            cart.splice(index, 1);
            if (cart.length === 0) {
                closeCart();
                updateCartUI();
            } else {
                openCart();
                updateCartUI();
            }
        }

        // Valider la commande
        async function validateOrder() {
            if (cart.length === 0) return;
            
            const orderItems = cart.map(item => ({
                id: item.id,
                name: item.name,
                price: item.price,
                quantity: item.quantity,
                type: item.type
            }));
            
            try {
                const response = await fetch(serverUrl + '/api/order', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        table_id: {{ table_id }},
                        items: orderItems
                    })
                });
                
                const result = await response.json();
                if (result.success) {
                    showNotification('✅ Commande validée !');
                    cart = [];
                    closeCart();
                    updateCartUI();
                } else {
                    showNotification('❌ Erreur lors de la commande');
                }
            } catch (error) {
                showNotification('❌ Erreur réseau');
            }
        }

        // Notification
        function showNotification(message) {
            const notification = document.createElement('div');
            notification.className = 'notification';
            notification.textContent = message;
            document.body.appendChild(notification);
            setTimeout(() => notification.remove(), 2000);
        }

        // Échapper HTML
        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }

        // Auto-refresh toutes les 30 secondes
        loadMenu();
        setInterval(loadMenu, 30000);
    </script>
</body>
</html>
'''

@app.route('/table/<int:table_id>')
def client_menu(table_id):
    """Page client pour une table"""
    return render_template_string(CLIENT_TEMPLATE, table_id=table_id, server_url=Config.SERVER_URL)

def run_web_server():
    """Démarre le serveur web client"""
    app.run(host='0.0.0.0', port=5001, debug=False)

if __name__ == '__main__':
    run_web_server()