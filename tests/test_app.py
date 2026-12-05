"""A FastAPI alkalmazás végpontjainak tesztjei."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["scps"] == 1000
    assert payload["mtf"] == 100


def test_home_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "Minden entitás" in response.text
    assert "1000" in response.text


def test_scp_page():
    response = client.get("/scp/scp-001.html")
    assert response.status_code == 200
    assert "SCP-001" in response.text


def test_scp_alias_redirects():
    response = client.get("/scp/001", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/scp/scp-001.html"


def test_mtf_index_redirects():
    response = client.get("/mtf", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/mtf/index.html"


def test_mtf_page():
    response = client.get("/mtf/lexicon-1.html")
    assert response.status_code == 200
    assert "Holt Nyelvek" in response.text


def test_mtf_alias_redirects():
    response = client.get("/mtf/Lexicon-1", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/mtf/lexicon-1.html"


def test_scps_api_search():
    response = client.get("/api/scps", params={"q": "tükröződő", "limit": 5})
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] > 0
    assert payload["count"] <= 5
    assert payload["items"]
    item = payload["items"][0]
    assert {"id", "title", "series", "object_class", "url"} <= set(item)


def test_scps_api_series_filter():
    response = client.get("/api/scps", params={"series": "early", "limit": 500})
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 36
    assert all(item["series"] == "early" for item in payload["items"])


def test_scp_api_detail():
    response = client.get("/api/scps/001")
    assert response.status_code == 200
    payload = response.json()
    assert payload["id"] == "001"
    assert payload["url"] == "/scp/scp-001.html"


def test_four_digit_scp_support():
    response = client.get("/api/scps/1000")
    assert response.status_code == 200
    assert response.json()["id"] == "1000"
    page = client.get("/scp/scp-1000.html")
    assert page.status_code == 200
    assert "SCP-1000" in page.text
    redirect = client.get("/scp/1000", follow_redirects=False)
    assert redirect.status_code == 307
    assert redirect.headers["location"] == "/scp/scp-1000.html"


def test_mtf_api_filter():
    response = client.get("/api/mtf", params={"category": "language"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 5
    assert len(payload["categories"]) == 20
    assert all(item["category_key"] == "language" for item in payload["items"])


def test_mtf_api_detail():
    response = client.get("/api/mtf/Lexicon-1")
    assert response.status_code == 200
    payload = response.json()
    assert payload["code"] == "Lexicon-1"
    assert payload["url"] == "/mtf/lexicon-1.html"


def test_api_404_is_json():
    response = client.get("/api/scps/1001")
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/json")


def test_html_404():
    response = client.get("/scp/1001")
    assert response.status_code == 404
    assert "404" in response.text
