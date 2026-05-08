import json
from flask import Flask, jsonify, request
from pathlib import Path

app = Flask(__name__)

DATA_FILE = Path(__file__).parent / 'data' / 'customers.json'
customers_data = []

def load_customers():
    """Load customer data from JSON file on startup"""
    global customers_data
    with open(DATA_FILE, 'r') as f:
        customers_data = json.load(f)
    print(f"Loaded {len(customers_data)} customers")

load_customers()

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"}), 200

@app.route('/api/customers', methods=['GET'])
def get_customers():
    """Return paginated list of customers"""
    page = request.args.get('page', default=1, type=int)
    limit = request.args.get('limit', default=10, type=int)
    
    if page < 1:
        page = 1
    if limit < 1:
        limit = 10
    
    total = len(customers_data)
    start = (page - 1) * limit
    end = start + limit
    
    return jsonify({
        "data": customers_data[start:end],
        "total": total,
        "page": page,
        "limit": limit
    }), 200

@app.route('/api/customers/<customer_id>', methods=['GET'])
def get_customer_by_id(customer_id):
    """Get single customer by ID"""
    customer = next((c for c in customers_data if c['customer_id'] == customer_id), None)
    
    if customer is None:
        return jsonify({"error": f"Customer with ID {customer_id} not found"}), 404
    
    return jsonify(customer), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
