import os

import psycopg
from flask import Flask, jsonify, render_template, request
from psycopg.rows import dict_row

app = Flask(__name__)


def get_db():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "brightshop"),
        user=os.getenv("DB_USER", "brightshop_app"),
        password=os.environ["DB_PASSWORD"],
        connect_timeout=5,
        row_factory=dict_row,
    )


def read_products():
    with get_db() as conn:
        products = conn.execute("SELECT * FROM products ORDER BY id").fetchall()

    for product in products:
        product["price"] = float(product["price"])

    return products


@app.route("/")
def home():
    return render_template("index.html", products=read_products())


@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/ready")
def readiness():
    try:
        with get_db() as conn:
            conn.execute("SELECT id FROM products LIMIT 1")

        return jsonify({"status": "ready", "database": "connected"}), 200

    except psycopg.Error:
        return jsonify({"status": "not ready", "database": "unavailable"}), 503


@app.route("/products")
def get_products():
    return jsonify(read_products()), 200


@app.route("/orders", methods=["GET"])
def get_orders():

    with get_db() as conn:
        rows = conn.execute("""
            SELECT o.id, o.total, o.status,
                   i.product_id, i.quantity
            FROM orders o
            JOIN order_items i ON o.id = i.order_id
            ORDER BY o.id, i.product_id
        """).fetchall()

    orders = {}

    for row in rows:
        order = orders.setdefault(
            row["id"],
            {
                "id": row["id"],
                "total": float(row["total"]),
                "status": row["status"],
                "items": {},
            },
        )

        order["items"][str(row["product_id"])] = row["quantity"]

    return jsonify(list(orders.values())), 200


@app.route("/orders", methods=["POST"])
def create_order():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    items = data.get("items")

    if not isinstance(items, dict) or not items:
        return jsonify({"error": "Cart is empty or invalid"}), 400

    validated = {}

    for product_id, quantity in items.items():
        if (
            not product_id.isascii()
            or not product_id.isdecimal()
            or len(product_id) > 10
        ):
            return jsonify({"error": "Invalid product ID"}), 400

        pid = int(product_id)

        if not 0 < pid <= 2147483647:
            return jsonify({"error": "Invalid product ID"}), 400

        if str(pid) != product_id:
            return jsonify({"error": "Invalid product ID"}), 400

        if type(quantity) is not int or quantity <= 0:
            return jsonify({"error": "Invalid quantity"}), 400

        validated[pid] = quantity

    with get_db() as conn:
        selected = []

        for product_id in sorted(validated):
            quantity = validated[product_id]

            product = conn.execute(
                """
                SELECT * FROM products
                WHERE id = %s
                FOR UPDATE
            """,
                (product_id,),
            ).fetchone()

            if product is None:
                return jsonify({"error": "Product not found"}), 404

            if quantity > product["stock"]:
                return jsonify({"error": "Insufficient stock"}), 409

            selected.append((product, quantity))

        total = sum(product["price"] * quantity for product, quantity in selected)

        order = conn.execute(
            """
            INSERT INTO orders (total, status)
            VALUES (%s, 'confirmed')
            RETURNING id, status, total
        """,
            (total,),
        ).fetchone()

        for product, quantity in selected:
            conn.execute(
                """
                INSERT INTO order_items
                (order_id, product_id, quantity, unit_price)
                VALUES (%s, %s, %s, %s)
            """,
                (order["id"], product["id"], quantity, product["price"]),
            )

            conn.execute(
                """
                UPDATE products
                SET stock = stock - %s
                WHERE id = %s
            """,
                (quantity, product["id"]),
            )

    return jsonify(
        {
            "id": order["id"],
            "items": items,
            "total": float(order["total"]),
            "status": order["status"],
        }
    ), 201


@app.errorhandler(psycopg.OperationalError)
def database_unavailable(error):
    app.logger.error("Database connection unavailable")
    return jsonify({"error": "Database unavailable"}), 503


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
