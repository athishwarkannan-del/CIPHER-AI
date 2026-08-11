import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_schema_endpoint():
    response = client.get("/api/v1/schema")
    assert response.status_code == 200
    data = response.json()
    assert "tables" in data

def test_chat_endpoint_top_products():
    payload = {
        "message": "Show me the top 5 products by revenue."
    }
    response = client.post("/api/v1/chat", json=payload)
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["sql"] is not None
    assert "SELECT" in res_data["sql"]
    assert res_data["data"] is not None
    assert res_data["chart"] is not None

def test_chat_endpoint_er_diagram():
    payload = {
        "message": "Draw the ER diagram for this database."
    }
    response = client.post("/api/v1/chat", json=payload)
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["diagram"] is not None
    assert "erDiagram" in res_data["diagram"]["mermaid_code"]
