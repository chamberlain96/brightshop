from flask import Flask, jsonify, render_template, request
from threading import Lock

app = Flask(__name__)

products = [
    {"id": 1, "name": "Wireless Headphones", "price": 49.99, "stock": 25},
    {"id": 2, "name": "Smartwatch", "price": 79.99, "stock": 15},
    {"id": 3, "name": "Laptop Backpack", "price": 39.99, "stock": 30},
    {"id": 4, "name": "Bluetooth Speaker", "price": 29.99, "stock": 20}
]

orders = []
inventory_lock = Lock()


@app.route("/")
def home():
    return render_template("index.html", products=products)


@app.route("/health")
def health():
   return jsonify({"status": "healthy"}), 200
@app.route("/products")
def get_products():
    return jsonify(products), 200


@app.route("/orders", methods=["GET"])
def get_orders():
    return jsonify(orders), 200


@app.route("/orders", methods=["POST"])
def create_order():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    items = data.get("items")

    if not isinstance(items, dict) or not items:
        return jsonify({"error": "Cart is empty or invalid"}), 400

    with inventory_lock:
        selected = []
        total_cents = 0

        for product_id, quantity in items.items():

            product = next(
                (p for p in products if str(p["id"]) == product_id),
                None
            )

            if product is None:
                return jsonify({"error": "Product not found"}), 404

            if type(quantity) is not int or quantity <= 0:
                return jsonify({"error": "Invalid quantity"}), 400

            if quantity > product["stock"]:
                return jsonify({"error": "Insufficient stock"}), 409

            selected.append((product, quantity))
            total_cents += round(product["price"] * 100) * quantity

        for product, quantity in selected:
            product["stock"] -= quantity

        order = {
            "id": len(orders) + 1,
            "items": items,
            "total": total_cents / 100,
            "status": "confirmed"
        }

        orders.append(order)

    return jsonify(order), 201


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)