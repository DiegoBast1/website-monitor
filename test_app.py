from types import SimpleNamespace

import requests

import app as monitor

def test_health():
    response = monitor.app.test_client().get("/health")
    assert response.json == {"status": "ok"}

def test_site_up(monkeypatch):
    fake = lambda url, timeout: SimpleNamespace(status_code=200)
    monkeypatch.setattr(monitor.requests, "get", fake)
    assert monitor.check("https://example.com").startswith("Up")

def test_site_down(monkeypatch):
    def fake(url, timeout):
        raise requests.ConnectionError()
    monkeypatch.setattr(monitor.requests, "get", fake)
    assert monitor.check("https://example.com") == "Down"