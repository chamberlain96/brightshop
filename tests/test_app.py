import pytest
from copy import deepcopy
from app.app import app, products, orders


@pytest.fixture
def client():
    original_products = deepcopy(products)
    original_orders = deepcopy(orders)

    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client

    products[:] = original_products
    orders[:] = original_orders


def test_homepage(client):
    response = client.get("/")

    assert response.status_code == 200


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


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
    assert response.get_json()["status"] == "confirmed"
    assert response.get_json()["total"] == 99.98


def test_inventory_update(client):
    initial_stock = products[0]["stock"]

    response = client.post(
        "/orders",
        json={"items": {"1": 2}}
    )

    assert response.status_code == 201
    assert products[0]["stock"] == initial_stock - 2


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
    initial_stock = products[0]["stock"]

    response = client.post(
        "/orders",
        json={"items": {"1": 2, "2": 1000}}
    )

    assert response.status_code == 409
    assert products[0]["stock"] == initial_stock
