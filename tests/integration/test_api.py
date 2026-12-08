# ruff: noqa: I001
from fastapi.testclient import TestClient
from supermarket_receipt_api.main import app

client = TestClient(app)


def test_read_root():
    """Vérifie que la racine de l'API répond correctement."""
    response = client.get("/")
    assert response.status_code in [200, 404]


def test_checkout_endpoint_structure():
    """Test d'intégration basique pour l'endpoint de checkout (cas nominal)."""
    payload = {"items": []}
    response = client.post("/checkout", json=payload)
    assert response.status_code in [200, 201, 422]


def test_checkout_invalid_payload():
    """Vérifie que l'API rejette (refuse) proprement un payload invalide ou mal structuré."""
    payload = {
        "items": "ceci_nest_pas_une_liste"  # Attendu : une liste d'articles
    }
    response = client.post("/checkout", json=payload)
    assert response.status_code == 422


def test_checkout_missing_required_fields():
    """Vérifie le refus lorsqu'il manque des champs obligatoires."""
    payload = {}
    response = client.post("/checkout", json=payload)
    assert response.status_code == 422


def test_checkout_with_promotion_matches_contract():
    """Vérifie le détail des lignes, la remise et les totaux sur un panier avec promotion."""
    payload = {
        "items": [
            {"product_id": "toothbrush", "quantity": 3},
            {"product_id": "milk", "quantity": 1},
        ]
    }
    response = client.post("/checkout", json=payload)

    assert response.status_code == 200
    body = response.json()

    assert body["lines"] == [
        {
            "product_id": "toothbrush",
            "name": "Brosse à dents",
            "quantity": 3,
            "unit": "piece",
            "unit_price_cents": 99,
            "subtotal_cents": 297,
            "discount_cents": 99,
            "total_cents": 198,
        },
        {
            "product_id": "milk",
            "name": "Brique de lait",
            "quantity": 1,
            "unit": "piece",
            "unit_price_cents": 100,
            "subtotal_cents": 100,
            "discount_cents": 0,
            "total_cents": 100,
        },
    ]
    assert body["subtotal_cents"] == 397
    assert body["discount_cents"] == 99
    assert body["total_cents"] == 298
