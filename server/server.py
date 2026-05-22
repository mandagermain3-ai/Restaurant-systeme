# server/server.py
from flask import Flask, request, jsonify, render_template_string, send_from_directory
from flask_cors import CORS
from server.database import Database
from config import Config
import threading
import webbrowser
import os

app = Flask(__name__)
CORS(app)

db = Database(Config.DB_PATH)

# Serve product images from assets/products
ASSETS_PRODUCTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'assets', 'products'))
os.makedirs(ASSETS_PRODUCTS_DIR, exist_ok=True)

@app.route('/assets/products/<path:filename>')
def assets_products(filename):
    return send_from_directory(ASSETS_PRODUCTS_DIR, filename)


@app.route('/api/upload_image', methods=['POST'])
def upload_image():
    if 'image' not in request.files:
        return jsonify({'success': False, 'error': 'No image provided'}), 400
    file = request.files['image']
    from werkzeug.utils import secure_filename
    filename = secure_filename(file.filename)
    save_path = os.path.join(ASSETS_PRODUCTS_DIR, filename)
    file.save(save_path)
    return jsonify({'success': True, 'url': f'/assets/products/{filename}', 'filename': filename})

# Template HTML pour le client mobile
CLIENT_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Menu Restaurant</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: #f5f5f5; padding: 20px; }
        .container { max-width: 600px; margin: 0 auto; }
        .header { background: #ff6b35; color: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
        .category { margin-bottom: 20px; }
        .category h2 { color: #333; margin-bottom: 10px; padding-bottom: 5px; border-bottom: 2px solid #ff6b35; }
        .product { background: white; padding: 15px; margin-bottom: 10px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); display: flex; justify-content: space-between; align-items: center; }
        .product-thumb img { width: 80px; height: 80px; object-fit: cover; border-radius: 8px; margin-right: 15px; }
        .product { display: flex; align-items: center; }
        .product > div.product-info { flex: 1; }
        .product-info h3 { color: #333; margin-bottom: 5px; }
        .product-info p { color: #666; font-size: 14px; }
        .product-price { font-size: 18px; font-weight: bold; color: #ff6b35; }
        .add-btn { background: #ff6b35; color: white; border: none; padding: 8px 15px; border-radius: 5px; cursor: pointer; font-size: 16px; }
        .add-btn:hover { background: #ff5722; }
        .cart { background: white; padding: 20px; border-radius: 10px; margin-top: 20px; position: sticky; bottom: 20px; box-shadow: 0 -2px 10px rgba(0,0,0,0.1); }
        .cart-item { display: flex; justify-content: space-between; margin-bottom: 10px; padding: 5px; }
        .cart-total { font-size: 20px; font-weight: bold; color: #ff6b35; margin-top: 10px; padding-top: 10px; border-top: 1px solid #ddd; }
        .validate-btn { background: #4caf50; color: white; border: none; padding: 12px; border-radius: 5px; cursor: pointer; font-size: 18px; width: 100%; margin-top: 10px; }
        .validate-btn:hover { background: #45a049; }
        .remove-btn { background: #f44336; color: white; border: none; padding: 2px 8px; border-radius: 3px; cursor: pointer; margin-left: 10px; }
        .quantity { display: inline-block; margin: 0 10px; min-width: 30px; text-align: center; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🍽️ Menu Restaurant</h1>
            <p>Table {{ table_id }}</p>
        </div>
        
        <div id="menu"></div>
        
        <div class="cart" id="cart" style="display:none;">
            <h3>🛒 Votre commande</h3>
            <div id="cart-items"></div>
            <div class="cart-total">Total: <span id="cart-total">0</span> €</div>
            <button class="validate-btn" onclick="validateOrder()">✅ Valider la commande</button>
        </div>
    </div>
    
    <script>
        let cart = [];
        
        async function loadMenu() {
            const response = await fetch('/api/products');
            const products = await response.json();
            const menuDiv = document.getElementById('menu');
            
            const categories = {};
            products.forEach(product => {
                if (!categories[product.category]) categories[product.category] = [];
                categories[product.category].push(product);
            });
            
            menuDiv.innerHTML = '';
            for (const [category, items] of Object.entries(categories)) {
                const categoryDiv = document.createElement('div');
                categoryDiv.className = 'category';
                categoryDiv.innerHTML = `<h2>${category}</h2>`;
                items.forEach(item => {
                    const productDiv = document.createElement('div');
                    productDiv.className = 'product';
                    let imgHtml = '';
                    if (item.image_url) {
                        imgHtml = `<div class="product-thumb"><img src="${item.image_url}" alt="${item.name}"/></div>`;
                    }
                    productDiv.innerHTML = `
                        ${imgHtml}
                        <div class="product-info">
                            <h3>${item.name}</h3>
                            <p>${item.category}</p>
                        </div>
                        <div>
                            <span class="product-price">${item.price.toFixed(2)} €</span>
                            <button class="add-btn" onclick="addToCart(${item.id}, '${item.name}', ${item.price}, '${item.type}')">➕</button>
                        </div>
                    `;
                    categoryDiv.appendChild(productDiv);
                });
                menuDiv.appendChild(categoryDiv);
            }
        }
        
        function addToCart(id, name, price, type) {
            const existingItem = cart.find(item => item.id === id);
            if (existingItem) {
                existingItem.quantity++;
            } else {
                cart.push({id, name, price, type, quantity: 1});
            }
            updateCart();
        }
        
        function removeFromCart(index) {
            cart.splice(index, 1);
            updateCart();
        }
        
        function updateQuantity(index, delta) {
            if (cart[index].quantity + delta > 0) {
                cart[index].quantity += delta;
                updateCart();
            }
        }
        
        function updateCart() {
            const cartDiv = document.getElementById('cart');
            const cartItemsDiv = document.getElementById('cart-items');
            const cartTotalSpan = document.getElementById('cart-total');
            
            if (cart.length === 0) {
                cartDiv.style.display = 'none';
                return;
            }
            
            cartDiv.style.display = 'block';
            let total = 0;
            cartItemsDiv.innerHTML = '';
            
            cart.forEach((item, index) => {
                total += item.price * item.quantity;
                const itemDiv = document.createElement('div');
                itemDiv.className = 'cart-item';
                itemDiv.innerHTML = `
                    <span>${item.name}</span>
                    <div>
                        <button onclick="updateQuantity(${index}, -1)">-</button>
                        <span class="quantity">${item.quantity}</span>
                        <button onclick="updateQuantity(${index}, 1)">+</button>
                        <span>${(item.price * item.quantity).toFixed(2)} €</span>
                        <button class="remove-btn" onclick="removeFromCart(${index})">✖</button>
                    </div>
                `;
                cartItemsDiv.appendChild(itemDiv);
            });
            
            cartTotalSpan.textContent = total.toFixed(2);
        }
        
        async function validateOrder() {
            if (cart.length === 0) return;
            
            const orderItems = cart.map(item => ({
                id: item.id,
                name: item.name,
                price: item.price,
                quantity: item.quantity,
                type: item.type
            }));
            
            const response = await fetch('/api/order', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    table_id: {{ table_id }},
                    items: orderItems
                })
            });
            
            const result = await response.json();
            if (result.success) {
                alert('Commande validée !');
                cart = [];
                updateCart();
            } else {
                alert('Erreur lors de la commande');
            }
        }
        
        loadMenu();
        setInterval(loadMenu, 30000);
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return jsonify({'status': 'Restaurant API Server', 'version': '1.0'})

@app.route('/table/<int:table_id>')
def client_menu(table_id):
    return render_template_string(CLIENT_TEMPLATE, table_id=table_id)

@app.route('/api/products')
def get_products():
    products = db.get_all_products()
    # Convert image filenames to full URLs
    for p in products:
        if p.get('image'):
            p['image_url'] = f"{Config.SERVER_URL}/assets/products/{p['image']}"
        else:
            p['image_url'] = None
    return jsonify(products)

@app.route('/api/order', methods=['POST'])
def create_order():
    data = request.json
    result = db.create_order(data['table_id'], data['items'])
    return jsonify({'success': True, **result})

@app.route('/api/orders/pending/<order_type>')
def get_pending_orders(order_type):
    orders = db.get_pending_orders_by_type(order_type)
    return jsonify(orders)

@app.route('/api/orders/complete/<int:pending_id>', methods=['POST'])
def complete_order(pending_id):
    db.complete_order_item(pending_id)
    return jsonify({'success': True})

@app.route('/api/orders/billing')
def get_billing_orders():
    orders = db.get_completed_orders_for_billing()
    return jsonify(orders)

@app.route('/api/products', methods=['POST'])
def add_product():
    data = request.json
    image = data.get('image')
    product_id = db.add_product(data['name'], data['price'], data['category'], data['type'], image)
    return jsonify({'success': True, 'id': product_id})

@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    data = request.json
    db.update_product(product_id, data.get('name'), data.get('price'), data.get('available'))
    return jsonify({'success': True})

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    db.delete_product(product_id)
    return jsonify({'success': True})

def run_server():
    app.run(host=Config.SERVER_HOST, port=Config.SERVER_PORT, debug=False, threaded=True)

if __name__ == '__main__':
    run_server()