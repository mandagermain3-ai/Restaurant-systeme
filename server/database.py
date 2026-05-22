# server/database.py
import sqlite3
import json
from datetime import datetime
import os

class Database:
    def __init__(self, db_path):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Initialise toutes les tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Table des produits
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                category TEXT NOT NULL,
                type TEXT NOT NULL,
                available BOOLEAN DEFAULT 1,
                image TEXT
            )
        ''')
        
        # Table des tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tables (
                id INTEGER PRIMARY KEY,
                qr_code TEXT,
                active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Table des commandes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                table_id INTEGER,
                order_number TEXT UNIQUE,
                items TEXT,
                total REAL,
                status TEXT,
                type TEXT,
                created_at TIMESTAMP,
                completed_at TIMESTAMP
            )
        ''')
        
        # Table des commandes en attente
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pending_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER,
                type TEXT,
                status TEXT,
                created_at TIMESTAMP
            )
        ''')
        
        # Insertion des produits par défaut
        cursor.execute("SELECT COUNT(*) FROM products")
        if cursor.fetchone()[0] == 0:
            default_products = [
                # Plats
                ("Pizza Margherita", 12.90, "Plat", "cuisine", 1, None),
                ("Pizza Pepperoni", 14.90, "Plat", "cuisine", 1, None),
                ("Burger Classic", 11.90, "Plat", "cuisine", 1, None),
                ("Pâtes Carbonara", 13.90, "Plat", "cuisine", 1, None),
                ("Salade César", 10.90, "Plat", "cuisine", 1, None),
                # Boissons
                ("Coca-Cola", 3.50, "Boisson", "bar", 1, None),
                ("Jus d'Orange", 4.00, "Boisson", "bar", 1, None),
                ("Bière Pression", 5.50, "Boisson", "bar", 1, None),
                ("Eau Minérale", 2.50, "Boisson", "bar", 1, None),
                ("Café", 2.00, "Boisson", "bar", 1, None)
            ]
            cursor.executemany(
                "INSERT INTO products (name, price, category, type, available, image) VALUES (?, ?, ?, ?, ?, ?)",
                default_products
            )
        
        # Insertion des tables par défaut
        cursor.execute("SELECT COUNT(*) FROM tables")
        if cursor.fetchone()[0] == 0:
            for i in range(1, 11):
                cursor.execute(
                    "INSERT INTO tables (id, qr_code, active) VALUES (?, ?, ?)",
                    (i, f"table_{i}", 1)
                )
        
        conn.commit()
        conn.close()
        # Ensure 'image' column exists on products table (migration for older DBs)
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("PRAGMA table_info(products)")
            cols = [row[1] for row in cursor.fetchall()]
            if 'image' not in cols:
                cursor.execute("ALTER TABLE products ADD COLUMN image TEXT")
                conn.commit()
        except Exception:
            pass
        finally:
            conn.close()
    
    # === Produits ===
    def get_all_products(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, price, category, type, available, image FROM products WHERE available=1")
        products = cursor.fetchall()
        conn.close()
        return [{'id': p[0], 'name': p[1], 'price': p[2], 'category': p[3], 'type': p[4], 'available': p[5], 'image': p[6]} for p in products]
    
    def add_product(self, name, price, category, type_, image=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO products (name, price, category, type, available, image) VALUES (?, ?, ?, ?, 1, ?)",
            (name, price, category, type_, image)
        )
        conn.commit()
        product_id = cursor.lastrowid
        conn.close()
        return product_id
    
    def update_product(self, product_id, name=None, price=None, available=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        if name:
            cursor.execute("UPDATE products SET name=? WHERE id=?", (name, product_id))
        if price:
            cursor.execute("UPDATE products SET price=? WHERE id=?", (price, product_id))
        if available is not None:
            cursor.execute("UPDATE products SET available=? WHERE id=?", (available, product_id))
        conn.commit()
        conn.close()
    
    def delete_product(self, product_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE products SET available=0 WHERE id=?", (product_id,))
        conn.commit()
        conn.close()
    
    # === Commandes ===
    def create_order(self, table_id, items):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        order_number = f"CMD-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        total = sum(item['price'] * item['quantity'] for item in items)
        items_json = json.dumps(items)
        
        cursor.execute(
            "INSERT INTO orders (table_id, order_number, items, total, status, created_at) VALUES (?, ?, ?, ?, 'pending', ?)",
            (table_id, order_number, items_json, total, datetime.now())
        )
        order_id = cursor.lastrowid
        
        # Créer les commandes pour cuisine et bar
        for item in items:
            order_type = item['type']
            cursor.execute(
                "INSERT INTO pending_orders (order_id, type, status, created_at) VALUES (?, ?, 'pending', ?)",
                (order_id, order_type, datetime.now())
            )
        
        conn.commit()
        conn.close()
        return {'order_id': order_id, 'order_number': order_number, 'total': total}
    
    def get_pending_orders_by_type(self, order_type):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT po.id, o.order_number, o.items, po.created_at
            FROM pending_orders po
            JOIN orders o ON po.order_id = o.id
            WHERE po.type = ? AND po.status = 'pending'
            ORDER BY po.created_at ASC
        ''', (order_type,))
        orders = cursor.fetchall()
        conn.close()
        
        result = []
        for order in orders:
            items = json.loads(order[2])
            # Filtrer les items par type
            filtered_items = [item for item in items if item['type'] == order_type]
            result.append({
                'pending_id': order[0],
                'order_number': order[1],
                'items': filtered_items,
                'created_at': order[3]
            })
        return result
    
    def complete_order_item(self, pending_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE pending_orders SET status='completed' WHERE id=?",
            (pending_id,)
        )
        conn.commit()
        conn.close()
    
    def get_completed_orders_for_billing(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT DISTINCT o.id, o.order_number, o.items, o.total, o.created_at
            FROM orders o
            JOIN pending_orders po ON o.id = po.order_id
            WHERE po.status = 'completed' AND o.status = 'pending'
        ''')
        orders = cursor.fetchall()
        
        result = []
        for order in orders:
            # Vérifier si tous les items sont complétés
            cursor.execute('''
                SELECT COUNT(*) FROM pending_orders 
                WHERE order_id = ? AND status != 'completed'
            ''', (order[0],))
            pending_count = cursor.fetchone()[0]
            
            if pending_count == 0:
                result.append({
                    'id': order[0],
                    'order_number': order[1],
                    'items': json.loads(order[2]),
                    'total': order[3],
                    'created_at': order[4]
                })
                cursor.execute(
                    "UPDATE orders SET status='completed' WHERE id=?",
                    (order[0],)
                )
        
        conn.commit()
        conn.close()
        return result