from fastapi.testclient import TestClient
from app.main import app
def test_pii_redaction_demo():
    c = TestClient(app)
    r = c.post("/v1/chat/completions", headers={"Authorization":"Bearer dev-internal-key"}, json={"model":"mock","user":"user_123","messages":[{"role":"user","content":"alice@example.com 123-45-6789"}]})
    assert r.status_code == 200
    assert "governance" in r.json()
