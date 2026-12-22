import pytest
import psycopg

from app.app import app, get_db


@pytest.fixture
def client(monkeypatch):

    monkeypatch.setenv("DB_NAME", "brightshop_test")
    monkeypatch.setitem(app.config, "TESTING", True)

    with get_db() as conn:

        database = conn.execute(
            "SELECT current_database() AS name"
        ).fetchone()

        assert database["name"] == "brightshop_test"

        conn.execute("DELETE FROM order_items")
        conn.execute("DELETE FROM orders")

        conn.execute("""
            UPDATE products
            SET stock = CASE id
                WHEN 1 THEN 25
                WHEN 2 THEN 15
                WHEN 3 THEN 30
                WHEN 4 THEN 20
                ELSE stock
            END
        """)

    with app.test_client() as client:
        yield client


def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_readiness(client):
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.get_json()["database"] == "connected"


def test_products(client):
    response = client.get("/products")

    assert response.status_code == 200
    assert len(response.get_json()) == 4


def test_create_order(client):
    response = client.post(
        "/orders",
        json={"items": {"1": 2}}
    )

    assert response.status_code == 201
    assert response.get_json()["total"] == 99.98
    assert response.get_json()["status"] == "confirmed"


def test_inventory_update(client):
    response = client.post(
        "/orders",
        json={"items": {"1": 2}}
    )

    assert response.status_code == 201

    with get_db() as conn:
        product = conn.execute(
            "SELECT stock FROM products WHERE id = 1"
        ).fetchone()

    assert product["stock"] == 23


def test_get_orders(client):
    client.post(
        "/orders",
        json={"items": {"1": 2}}
    )

    response = client.get("/orders")

    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_insufficient_stock(client):
    response = client.post(
        "/orders",
        json={"items": {"1": 1000}}
    )

    assert response.status_code == 409


def test_invalid_quantity(client):
    response = client.post(
        "/orders",
        json={"items": {"1": -2}}
    )

    assert response.status_code == 400


def test_empty_cart(client):
    response = client.post(
        "/orders",
        json={"items": {}}
    )

    assert response.status_code == 400


def test_product_not_found(client):
    response = client.post(
        "/orders",
        json={"items": {"999": 1}}
    )

    assert response.status_code == 404


def test_failed_order_preserves_inventory(client):
    response = client.post(
        "/orders",
        json={"items": {"1": 2, "2": 1000}}
    )

    assert response.status_code == 409

    with get_db() as conn:
        product = conn.execute(
            "SELECT stock FROM products WHERE id = 1"
        ).fetchone()

        orders = conn.execute(
            "SELECT COUNT(*) AS count FROM orders"
        ).fetchone()

    assert product["stock"] == 25
    assert orders["count"] == 0


def test_database_transaction_rollback(client):

    with pytest.raises(psycopg.errors.CheckViolation):

        with get_db() as conn:

            conn.execute("""
                INSERT INTO orders (total)
                VALUES (49.99)
            """)

            conn.execute("""
                UPDATE products
                SET stock = -1
                WHERE id = 1
            """)

    with get_db() as conn:

        orders = conn.execute(
            "SELECT COUNT(*) AS count FROM orders"
        ).fetchone()

        product = conn.execute(
            "SELECT stock FROM products WHERE id = 1"
        ).fetchone()

    assert orders["count"] == 0
    assert product["stock"] == 25