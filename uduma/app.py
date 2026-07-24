#!/usr/bin/env python3
"""
Uduma E-commerce System - Backend API
Flask-based REST API with product management and cart functionality
"""

from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import json
import os
from datetime import datetime

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# Data file paths
PRODUCTS_FILE = 'data/products.json'
ORDERS_FILE = 'data/orders.json'

# Initialize data files if they don't exist
def init_data_files():
    if not os.path.exists(PRODUCTS_FILE):
        default_products = [
            {"id": 1, "name": "Wireless Headphones Pro", "category": "electronics", "price": 79.99, 
             "image": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&h=200&fit=crop", 
             "stock": 50},
            {"id": 2, "name": "Premium Cotton T-Shirt", "category": "clothing", "price": 29.99,
             "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=300&h=200&fit=crop",
             "stock": 100},
            {"id": 3, "name": "The Art of Coding", "category": "books", "price": 39.99,
             "image": "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=300&h=200&fit=crop",
             "stock": 30},
            {"id": 4, "name": "Modern Desk Lamp", "category": "home", "price": 49.99,
             "image": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=300&h=200&fit=crop",
             "stock": 45},
            {"id": 5, "name": "Smart Watch Series X", "category": "electronics", "price": 199.99,
             "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=300&h=200&fit=crop",
             "stock": 20},
            {"id": 6, "name": "Denim Jacket Classic", "category": "clothing", "price": 69.99,
             "image": "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=300&h=200&fit=crop",
             "stock": 35},
            {"id": 7, "name": "Learning Python", "category": "books", "price": 49.99,
             "image": "https://images.unsplash.com/photo-1532012197267-da84d127e765?w=300&h=200&fit=crop",
             "stock": 25},
            {"id": 8, "name": "Ceramic Plant Pot", "category": "home", "price": 24.99,
             "image": "https://images.unsplash.com/photo-1485955900006-10f4d324d411?w=300&h=200&fit=crop",
             "stock": 60}
        ]
        with open(PRODUCTS_FILE, 'w') as f:
            json.dump(default_products, f, indent=2)
    
    if not os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, 'w') as f:
            json.dump([], f, indent=2)

def load_products():
    with open(PRODUCTS_FILE, 'r') as f:
        return json.load(f)

def save_products(products):
    with open(PRODUCTS_FILE, 'w') as f:
        json.dump(products, f, indent=2)

def load_orders():
    with open(ORDERS_FILE, 'r') as f:
        return json.load(f)

def save_orders(orders):
    with open(ORDERS_FILE, 'w') as f:
        json.dump(orders, f, indent=2)

# Routes
@app.route('/')
def index():
    """Serve the main application page"""
    return render_template('index.html')

@app.route('/static/<path:path>')
def serve_static(path):
    """Serve static files"""
    return send_from_directory('static', path)

@app.route('/api/products', methods=['GET'])
def get_products():
    """Get all products with optional filtering"""
    products = load_products()
    
    # Query parameters
    category = request.args.get('category')
    search = request.args.get('search', '').lower()
    sort = request.args.get('sort', 'default')
    
    # Filter by category
    if category and category != 'all':
        products = [p for p in products if p['category'] == category]
    
    # Search filter
    if search:
        products = [p for p in products if search in p['name'].lower() or search in p['category'].lower()]
    
    # Sort
    if sort == 'price-asc':
        products.sort(key=lambda x: x['price'])
    elif sort == 'price-desc':
        products.sort(key=lambda x: x['price'], reverse=True)
    elif sort == 'name':
        products.sort(key=lambda x: x['name'])
    
    return jsonify({
        'status': 'success',
        'count': len(products),
        'products': products
    })

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get a single product by ID"""
    products = load_products()
    product = next((p for p in products if p['id'] == product_id), None)
    
    if product:
        return jsonify({'status': 'success', 'product': product})
    return jsonify({'status': 'error', 'message': 'Product not found'}), 404

@app.route('/api/products', methods=['POST'])
def create_product():
    """Create a new product (admin endpoint)"""
    data = request.get_json()
    
    required_fields = ['name', 'category', 'price']
    if not all(field in data for field in required_fields):
        return jsonify({'status': 'error', 'message': 'Missing required fields'}), 400
    
    products = load_products()
    new_id = max([p['id'] for p in products], default=0) + 1
    
    new_product = {
        'id': new_id,
        'name': data['name'],
        'category': data['category'],
        'price': float(data['price']),
        'image': data.get('image', 'https://via.placeholder.com/300x200'),
        'stock': int(data.get('stock', 100))
    }
    
    products.append(new_product)
    save_products(products)
    
    return jsonify({'status': 'success', 'product': new_product}), 201

@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    """Update a product (admin endpoint)"""
    data = request.get_json()
    products = load_products()
    
    product = next((p for p in products if p['id'] == product_id), None)
    if not product:
        return jsonify({'status': 'error', 'message': 'Product not found'}), 404
    
    # Update fields
    product['name'] = data.get('name', product['name'])
    product['category'] = data.get('category', product['category'])
    product['price'] = float(data.get('price', product['price']))
    product['image'] = data.get('image', product['image'])
    product['stock'] = int(data.get('stock', product['stock']))
    
    save_products(products)
    return jsonify({'status': 'success', 'product': product})

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    """Delete a product (admin endpoint)"""
    products = load_products()
    products = [p for p in products if p['id'] != product_id]
    save_products(products)
    return jsonify({'status': 'success', 'message': 'Product deleted'})

@app.route('/api/orders', methods=['POST'])
def create_order():
    """Create a new order from cart items"""
    data = request.get_json()
    
    if not data or 'items' not in data or not data['items']:
        return jsonify({'status': 'error', 'message': 'Cart is empty'}), 400
    
    # Calculate total
    total = sum(item['price'] * item['quantity'] for item in data['items'])
    
    order = {
        'id': len(load_orders()) + 1,
        'items': data['items'],
        'total': total,
        'status': 'pending',
        'created_at': datetime.now().isoformat()
    }
    
    orders = load_orders()
    orders.append(order)
    save_orders(orders)
    
    return jsonify({
        'status': 'success',
        'message': 'Order placed successfully',
        'order_id': order['id'],
        'total': total
    }), 201

@app.route('/api/orders', methods=['GET'])
def get_orders():
    """Get all orders"""
    orders = load_orders()
    return jsonify({'status': 'success', 'orders': orders})

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get all unique categories"""
    products = load_products()
    categories = list(set(p['category'] for p in products))
    return jsonify({'status': 'success', 'categories': categories})

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get store statistics"""
    products = load_products()
    orders = load_orders()
    
    total_products = len(products)
    total_orders = len(orders)
    total_revenue = sum(order['total'] for order in orders)
    
    return jsonify({
        'status': 'success',
        'stats': {
            'total_products': total_products,
            'total_orders': total_orders,
            'total_revenue': total_revenue
        }
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'status': 'error', 'message': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'status': 'error', 'message': 'Internal server error'}), 500

if __name__ == '__main__':
    init_data_files()
    print("=" * 60)
    print("🛍️  Uduma E-commerce Server")
    print("=" * 60)
    print(f"📍 Server running at: http://localhost:5000")
    print(f"📁 Products data: {PRODUCTS_FILE}")
    print(f"📁 Orders data: {ORDERS_FILE}")
    print("=" * 60)
    print("📋 API Endpoints:")
    print("  GET  /api/products           - List products")
    print("  GET  /api/products/<id>      - Get product")
    print("  POST /api/products           - Create product")
    print("  PUT  /api/products/<id>      - Update product")
    print("  DELETE /api/products/<id>    - Delete product")
    print("  POST /api/orders             - Place order")
    print("  GET  /api/orders             - List orders")
    print("  GET  /api/categories         - Get categories")
    print("  GET  /api/stats              - Get statistics")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)