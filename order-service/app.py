
from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

# Inventory service address
INVENTORY_URL = os.environ.get(
    "INVENTORY_URL",
    "http://inventory-service:5001"
)

# API to place an order
@app.route('/order', methods=['POST'])
def place_order():

    data = request.get_json()

    product = data.get('product')
    quantity = data.get('quantity')

    # Validate order details
    if not product or type(quantity) != int or quantity <= 0:
        return jsonify({
            "message": "Valid product and positive quantity required"
        }), 400

    try:
        # Synchronous request to Inventory Service
        response = requests.get(
            f"{INVENTORY_URL}/inventory/{product}",
            timeout=10
        )

        # Wait for Inventory Service response
        if response.status_code != 200:
            return jsonify({
                "message": "Product not found"
            }), 404

        inventory_data = response.json()

        available = inventory_data["available_quantity"]

        # Check available stock
        if available >= quantity:

            return jsonify({
                "order_status": "Confirmed",
                "product": product,
                "quantity": quantity,
                "message": "Order placed successfully"
            }), 200

        else:

            return jsonify({
                "order_status": "Rejected",
                "message": "Insufficient stock",
                "available_quantity": available
            }), 409

    except requests.exceptions.RequestException:
        return jsonify({
            "message": "Inventory Service unavailable"
        }), 503


if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
