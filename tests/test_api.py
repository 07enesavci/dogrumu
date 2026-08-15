from fastapi.testclient import TestClient

from backend.api import app, get_scan
from backend.findings import Finding
from backend.scanner import ScanReport


def _client(report):
    c = TestClient(app)
    app.dependency_overrides[get_scan] = lambda: (lambda text, url=None: report)
    return c


def teardown_function():
    app.dependency_overrides.clear()


def test_health():
    assert TestClient(app).get("/health").json() == {"status": "ok"}


def test_analyze_returns_report():
    report = ScanReport(
        text_len=40, score=60, verdict="güvenilmez",
        flags=["Tıklama-tuzağı / sansasyonel dil kullanılıyor"],
        findings=[Finding("clickbait", "Tıklama-tuzağı / sansasyonel dil kullanılıyor", 20)],
    )
    c = _client(report)
    resp = c.post("/analyze", json={"text": "ŞOK haber"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["verdict"] == "güvenilmez"
    assert body["score"] == 60
    assert body["findings"][0]["code"] == "clickbait"


def test_analyze_requires_text_or_url():
    resp = TestClient(app).post("/analyze", json={})
    assert resp.status_code == 422


def test_analyze_rejects_all_blank():
    resp = TestClient(app).post("/analyze", json={"text": "   ", "url": ""})
    assert resp.status_code == 422
