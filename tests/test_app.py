from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json()["status"] == "ok"

def test_billing_ticket_is_p1_when_urgent():
    r = client.post("/triage", json={"text": "I was charged twice, refund me ASAP"}).json()
    assert r["category"] == "billing" and r["priority"] == "P1"

def test_cache_hit_counted():
    client.post("/triage", json={"text": "my login is locked"})
    client.post("/triage", json={"text": "my login is locked"})
    assert client.get("/metrics").json()["cache_hits"] >= 1
