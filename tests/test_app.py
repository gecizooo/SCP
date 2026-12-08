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
    assert payload["scps"] == 3000
    assert payload["mtf"] == 100
    assert payload["devil"] == 5000
    assert payload["pc"] == 100
    assert payload["item"] == 10000
    assert payload["gates"] == 100
    assert payload["anomaly"] == 100
    assert payload["interdimidri"] == 200
    assert payload["gu"] == 265
    assert payload["ghoul"] == 100
    assert payload["sins"] == 100
    assert payload["shadow"] == 1000
    assert payload["library"] == 1472
    assert payload["levels"] == 6
    assert payload["simple_scps"] == 4000
    assert payload["total_scps"] == 7000
    assert payload["council"] == 5
    assert payload["dimension"] == 100


def test_home_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "Minden entitás" in response.text
    assert "3000" in response.text
    assert "council/index.html" in response.text
    assert "dimension/index.html" in response.text


def test_scp_nav_group_and_clean_footer():
    text = client.get("/").text
    assert 'class="nav-dropdown' in text
    nav = text.split("<nav", 1)[1].split("</nav>", 1)[0]
    footer = text.split('<div class="site-footer__links">', 1)[1].split("</div>", 1)[0]
    for label in (
        "SCP-DEVIL", "SCP-PC", "SCP-ITEM", "SCP-GATES", "SCP-ANOMALY",
        "SCP-GU", "SCP-GHOUL", "SCP-SINS", "SCP-SHADOW", "SCP-7K",
    ):
        assert label in nav
    assert "7K SCP" not in footer
    assert "SCP-DEVIL" not in footer
    assert "SCP-SHADOW" not in footer


def test_world_map_page_and_data():
    response = client.get("/terkep/index.html")
    assert response.status_code == 200
    assert "data-map-seed" in response.text
    assert "worldmap.js" in response.text
    assert "VILÁGTÉRKÉP" in response.text

    svg = client.get("/terkep/map.svg")
    assert svg.status_code == 200
    assert "image/svg+xml" in svg.headers["content-type"]
    assert "ENTITÁS-ARCHÍVUM / VILÁGTÉRKÉP" in svg.text

    data = client.get("/terkep/markers.json").json()
    assert data["seed"] == "scp-entitas-archivum-2026-12-08"
    assert len(data["sections"]) == 17
    assert len(data["markers"]) == 8751
    assert all(0 <= marker["x"] <= data["width"] for marker in data["markers"])
    assert all(0 <= marker["y"] <= data["height"] for marker in data["markers"])

    redirect = client.get("/terkep", follow_redirects=False)
    assert redirect.status_code == 307
    assert redirect.headers["location"] == "/terkep/index.html"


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
    response = client.get("/api/scps/3010")
    assert response.status_code == 200
    assert response.json()["id"] == "3010"
    page = client.get("/scp/scp-3010.html")
    assert page.status_code == 200
    assert "SCP-3010" in page.text
    redirect = client.get("/scp/3010", follow_redirects=False)
    assert redirect.status_code == 307
    assert redirect.headers["location"] == "/scp/scp-3010.html"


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


def test_devil_index_and_detail():
    response = client.get("/devil/index.html")
    assert response.status_code == 200
    assert "SCP-DEVIL-001" in response.text
    assert "SCP-DEVIL-2000" in response.text
    assert "Chainsaw" in response.text
    assert "devil-3k/index.html" in response.text

    detail = client.get("/devil/scp-devil-001.html")
    assert detail.status_code == 200
    assert "Chainsaw Devil" in detail.text

    later_detail = client.get("/devil/scp-devil-2000.html")
    assert later_detail.status_code == 200

    simple_index = client.get("/devil-3k/index.html")
    assert simple_index.status_code == 200
    assert "SCP-DEVIL-2001" in simple_index.text
    assert "SCP-DEVIL-5000" in simple_index.text
    assert "Masked War Devil" in simple_index.text


def test_devil_alias_redirects():
    response = client.get("/devil/001", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/devil/scp-devil-001.html"

    response = client.get("/devil/2000", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/devil/scp-devil-2000.html"

    response = client.get("/devil/3400", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/devil-3k/index.html#scp-devil-3400"

    response = client.get("/devil/5000", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/devil-3k/index.html#scp-devil-5000"


def test_devil_api():
    response = client.get("/api/devil")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 5000
    assert payload["limit"] == 50
    assert payload["count"] == 50
    assert len(payload["items"]) == 50

    filtered = client.get("/api/devil", params={"class": "keter"})
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1492
    assert all(
        item["danger_class"] == "Keter" for item in filtered.json()["items"]
    )

    detail = client.get("/api/devil/001")
    assert detail.status_code == 200
    assert detail.json()["url"] == "/devil/scp-devil-001.html"

    middle = client.get("/api/devil/2000")
    assert middle.status_code == 200
    assert middle.json()["url"] == "/devil/scp-devil-2000.html"

    last = client.get("/api/devil/5000")
    assert last.status_code == 200
    assert last.json()["url"] == "/devil-3k/index.html#scp-devil-5000"


def test_pc_index_and_detail():
    response = client.get("/pc/index.html")
    assert response.status_code == 200
    assert "SCP-PC-001" in response.text
    assert "SCP-PC-051" in response.text
    assert "SCP-PC-100" in response.text
    assert "Reset" in response.text
    assert "Vírus" in response.text

    detail = client.get("/pc/scp-pc-001.html")
    assert detail.status_code == 200
    assert "Az éjszakai Reset-hurok" in detail.text

    virus_detail = client.get("/pc/scp-pc-051.html")
    assert virus_detail.status_code == 200
    assert "Az éjszakai Vírus" in virus_detail.text

    last_detail = client.get("/pc/scp-pc-100.html")
    assert last_detail.status_code == 200
    assert "A néma Folyamat-szellem" in last_detail.text


def test_pc_alias_redirects():
    response = client.get("/pc/001", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/pc/scp-pc-001.html"

    response = client.get("/pc/scp-pc-050", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/pc/scp-pc-050.html"

    response = client.get("/pc/100", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/pc/scp-pc-100.html"


def test_pc_api():
    response = client.get("/api/pc")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 100
    assert payload["limit"] == 50
    assert payload["count"] == 50
    assert len(payload["items"]) == 50

    filtered = client.get("/api/pc", params={"class": "safe"})
    assert filtered.status_code == 200
    filtered_payload = filtered.json()
    assert filtered_payload["total"] == 25
    assert all(
        item["danger_class"] == "Safe" for item in filtered_payload["items"]
    )

    detail = client.get("/api/pc/001")
    assert detail.status_code == 200
    assert detail.json()["url"] == "/pc/scp-pc-001.html"

    last = client.get("/api/pc/100")
    assert last.status_code == 200
    assert last.json()["url"] == "/pc/scp-pc-100.html"


def test_item_index_and_detail():
    response = client.get("/item/index.html")
    assert response.status_code == 200
    assert "SCP-ITEM-001" in response.text
    assert "SCP-ITEM-100" in response.text
    assert "item-10k/index.html" in response.text
    assert "jótékony" in response.text

    detail = client.get("/item/scp-item-001.html")
    assert detail.status_code == 200
    assert "A meleg Gyógyító Kéz" in detail.text
    assert "Használati útmutató" in detail.text

    simple_index = client.get("/item-10k/index.html")
    assert simple_index.status_code == 200
    assert "SCP-ITEM-101" in simple_index.text
    assert "SCP-ITEM-10000" in simple_index.text
    assert "Az üveg Időkapszula" in simple_index.text


def test_item_alias_redirects():
    response = client.get("/item/001", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/item/scp-item-001.html"

    response = client.get("/item/scp-item-100", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/item/scp-item-100.html"

    response = client.get("/item/10000", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/item-10k/index.html#scp-item-10000"


def test_item_api():
    response = client.get("/api/item")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 10000
    assert payload["limit"] == 50
    assert payload["count"] == 50
    assert len(payload["items"]) == 50

    filtered = client.get("/api/item", params={"class": "safe"})
    assert filtered.status_code == 200
    filtered_payload = filtered.json()
    assert filtered_payload["total"] == 5000
    assert all(
        item["danger_class"] == "Safe" for item in filtered_payload["items"]
    )

    detail = client.get("/api/item/001")
    assert detail.status_code == 200
    assert detail.json()["url"] == "/item/scp-item-001.html"

    last = client.get("/api/item/10000")
    assert last.status_code == 200
    assert last.json()["url"] == "/item-10k/index.html#scp-item-10000"


def test_gates_index_and_detail():
    response = client.get("/gates/index.html")
    assert response.status_code == 200
    assert "SCP-GATES-001" in response.text
    assert "SCP-GATES-100" in response.text
    assert "kapu" in response.text

    detail = client.get("/gates/scp-gates-001.html")
    assert detail.status_code == 200
    assert "A vörös Ajtó" in detail.text
    assert "Aktiválás / használat" in detail.text


def test_gates_alias_redirects():
    response = client.get("/gates/001", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/gates/scp-gates-001.html"

    response = client.get("/gates/scp-gates-100", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/gates/scp-gates-100.html"


def test_gates_api():
    response = client.get("/api/gates")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 100
    assert payload["limit"] == 50
    assert payload["count"] == 50

    filtered = client.get("/api/gates", params={"class": "safe"})
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 40

    detail = client.get("/api/gates/001")
    assert detail.status_code == 200
    assert detail.json()["url"] == "/gates/scp-gates-001.html"

    last = client.get("/api/gates/100")
    assert last.status_code == 200
    assert last.json()["url"] == "/gates/scp-gates-100.html"


def test_anomaly_index_and_detail():
    response = client.get("/anomaly/index.html")
    assert response.status_code == 200
    assert "SCP-ANOMALY-001" in response.text
    assert "SCP-ANOMALY-100" in response.text
    assert "anomália" in response.text

    detail = client.get("/anomaly/scp-anomaly-001.html")
    assert detail.status_code == 200
    assert "A lassú Fényjelenség" in detail.text
    assert "Anomália hatása" in detail.text


def test_anomaly_alias_redirects():
    response = client.get("/anomaly/001", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/anomaly/scp-anomaly-001.html"

    response = client.get("/anomaly/scp-anomaly-100", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/anomaly/scp-anomaly-100.html"


def test_anomaly_api():
    response = client.get("/api/anomaly")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 100
    assert payload["limit"] == 50
    assert payload["count"] == 50

    filtered = client.get("/api/anomaly", params={"class": "euclid"})
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 50

    detail = client.get("/api/anomaly/001")
    assert detail.status_code == 200
    assert detail.json()["url"] == "/anomaly/scp-anomaly-001.html"

    last = client.get("/api/anomaly/100")
    assert last.status_code == 200
    assert last.json()["url"] == "/anomaly/scp-anomaly-100.html"


def test_interdimidri_index_and_detail():
    response = client.get("/interdimidri/index.html")
    assert response.status_code == 200
    assert "SCP-INTERDIMIDRI-001" in response.text
    assert "SCP-INTERDIMIDRI-101" in response.text
    assert "SCP-INTERDIMIDRI-200" in response.text
    assert "-_-___ &gt;;* &gt;*;" in response.text
    assert "map.html" in response.text

    dimension = client.get("/dimension/index.html")
    assert "Interdimidri" in dimension.text
    assert "Random térkép" in dimension.text

    detail = client.get("/interdimidri/scp-interdimidri-001.html")
    assert detail.status_code == 200
    assert "A vörös Fölérendelt Sík" in detail.text
    assert "Beszéd / Utterance" in detail.text
    assert "Fordítás / Translation" in detail.text

    map_page = client.get("/interdimidri/map.html")
    assert map_page.status_code == 200
    assert "Rajzolt" in map_page.text
    assert "<canvas" in map_page.text
    assert "interdimidri-map.js" in map_page.text
    assert "interdimidri-map-data" in map_page.text
    assert "map-random-count" in map_page.text
    assert "SCP-INTERDIMIDRI-101" in map_page.text
    assert "SCP-INTERDIMIDRI-200" in map_page.text

    last_detail = client.get("/interdimidri/scp-interdimidri-200.html")
    assert last_detail.status_code == 200
    assert "A 200-as" in last_detail.text


def test_interdimidri_alias_redirects():
    response = client.get("/interdimidri/001", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/interdimidri/scp-interdimidri-001.html"

    response = client.get("/interdimidri/200", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/interdimidri/scp-interdimidri-200.html"


def test_interdimidri_api():
    response = client.get("/api/interdimidri")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 200
    assert payload["limit"] == 50
    assert payload["count"] == 50
    assert all(item["utterance"] for item in payload["items"])

    filtered = client.get("/api/interdimidri", params={"class": "safe"})
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 60

    detail = client.get("/api/interdimidri/001")
    assert detail.status_code == 200
    assert detail.json()["url"] == "/interdimidri/scp-interdimidri-001.html"
    assert detail.json()["utterance"] == "-_-___ >;* >*;"

    last = client.get("/api/interdimidri/200")
    assert last.status_code == 200
    assert last.json()["url"] == "/interdimidri/scp-interdimidri-200.html"


def test_gu_index_and_detail():
    response = client.get("/gu/index.html")
    assert response.status_code == 200
    assert "SCP-GU-001" in response.text
    assert "SCP-GU-265" in response.text
    assert "Moonlight Gu" in response.text
    assert "Thieves Den" in response.text

    detail = client.get("/gu/scp-gu-001.html")
    assert detail.status_code == 200
    assert "Moonlight Gu" in detail.text
    assert "Gu-hatás" in detail.text
    assert "Rank, eredet és megjegyzések" in detail.text


def test_gu_alias_redirects():
    response = client.get("/gu/001", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/gu/scp-gu-001.html"

    response = client.get("/gu/265", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/gu/scp-gu-265.html"


def test_gu_api():
    response = client.get("/api/gu", params={"limit": 300})
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 265
    assert payload["count"] == 265
    assert all(item["gu_rank"] for item in payload["items"])

    filtered = client.get("/api/gu", params={"class": "keter", "limit": 300})
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 115

    detail = client.get("/api/gu/001")
    assert detail.status_code == 200
    assert detail.json()["name"] == "Moonlight Gu"
    assert detail.json()["url"] == "/gu/scp-gu-001.html"

    last = client.get("/api/gu/265")
    assert last.status_code == 200
    assert last.json()["url"] == "/gu/scp-gu-265.html"


def test_ghoul_index_and_detail():
    response = client.get("/ghoul/index.html")
    assert response.status_code == 200
    assert "SCP-GHOUL-001" in response.text
    assert "SCP-GHOUL-100" in response.text
    assert "Ukaku" in response.text
    assert "Aogiri" in response.text

    detail = client.get("/ghoul/scp-ghoul-001.html")
    assert detail.status_code == 200
    assert "A vörös Ukaku" in detail.text
    assert "Kagune-hatás" in detail.text
    assert "RC, CCG és megjegyzések" in detail.text


def test_ghoul_alias_redirects():
    response = client.get("/ghoul/001", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/ghoul/scp-ghoul-001.html"

    response = client.get("/ghoul/100", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/ghoul/scp-ghoul-100.html"


def test_ghoul_api():
    response = client.get("/api/ghoul")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 100
    assert payload["limit"] == 50
    assert payload["count"] == 50
    assert all(item["rc_type"] and item["threat_rating"] for item in payload["items"])

    filtered = client.get("/api/ghoul", params={"class": "keter"})
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 36

    detail = client.get("/api/ghoul/001")
    assert detail.status_code == 200
    assert detail.json()["name"] == "A vörös Ukaku"
    assert detail.json()["url"] == "/ghoul/scp-ghoul-001.html"

    last = client.get("/api/ghoul/100")
    assert last.status_code == 200
    assert last.json()["url"] == "/ghoul/scp-ghoul-100.html"


def test_sins_index_and_detail():
    response = client.get("/sins/index.html")
    assert response.status_code == 200
    assert "SCP-SINS-001" in response.text
    assert "SCP-SINS-100" in response.text
    assert "Meliodas" in response.text
    assert "Full Counter" in response.text

    detail = client.get("/sins/scp-sins-001.html")
    assert detail.status_code == 200
    assert "Meliodas, a Harag Sárkánya" in detail.text
    assert "Képesség / hatás" in detail.text
    assert "Használat / korlátozás" in detail.text


def test_sins_alias_redirects():
    response = client.get("/sins/001", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/sins/scp-sins-001.html"

    response = client.get("/sins/100", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/sins/scp-sins-100.html"


def test_sins_api():
    response = client.get("/api/sins")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 100
    assert payload["count"] == 50
    assert all(item["category"] for item in payload["items"])

    filtered = client.get("/api/sins", params={"class": "keter"})
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 43

    detail = client.get("/api/sins/001")
    assert detail.status_code == 200
    assert detail.json()["name"] == "Meliodas, a Harag Sárkánya"
    assert detail.json()["url"] == "/sins/scp-sins-001.html"

    last = client.get("/api/sins/100")
    assert last.status_code == 200
    assert last.json()["url"] == "/sins/scp-sins-100.html"


def test_shadow_index_and_detail():
    response = client.get("/shadow/index.html")
    assert response.status_code == 200
    assert "SCP-SHADOW-001" in response.text
    assert "SCP-SHADOW-1000" in response.text
    assert "Shadow Slave" in response.text

    detail = client.get("/shadow/scp-shadow-001.html")
    assert detail.status_code == 200
    assert "Shadow Slave Aspect" in detail.text
    assert "Képesség / hatás" in detail.text
    assert "Használat / korlátozás" in detail.text


def test_shadow_alias_redirects():
    response = client.get("/shadow/001", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/shadow/scp-shadow-001.html"

    response = client.get("/shadow/1000", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/shadow/scp-shadow-1000.html"


def test_shadow_api():
    response = client.get("/api/shadow")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 1000
    assert payload["count"] == 50
    assert all(item["category"] for item in payload["items"])

    filtered = client.get("/api/shadow", params={"class": "keter"})
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 300

    detail = client.get("/api/shadow/001")
    assert detail.status_code == 200
    assert detail.json()["name"] == "A Fekete Shadow Slave Aspect"
    assert detail.json()["url"] == "/shadow/scp-shadow-001.html"

    last = client.get("/api/shadow/1000")
    assert last.status_code == 200
    assert last.json()["url"] == "/shadow/scp-shadow-1000.html"


def test_library_index_and_api():
    response = client.get("/library/index.html")
    assert response.status_code == 200
    assert "ILL-0001" in response.text
    assert "ILL-1472" in response.text
    assert "1472" in response.text
    assert "data-library-grid" in response.text
    assert "library.js" in response.text

    api = client.get("/api/library", params={"limit": 2000})
    assert api.status_code == 200
    payload = api.json()
    assert payload["total"] == 1472
    assert payload["count"] == 1472
    assert payload["items"][0]["catalog"] == "ILL-0001"
    assert payload["items"][-1]["catalog"] == "ILL-1472"

    filtered = client.get("/api/library", params={"category": "okkult", "limit": 2000})
    assert filtered.status_code == 200
    assert filtered.json()["total"] > 0
    assert all(item["category_key"] == "okkult" for item in filtered.json()["items"])

    detail = client.get("/api/library/ILL-0001")
    assert detail.status_code == 200
    assert detail.json()["title"] == "Arany Könyv"


def test_library_redirects():
    response = client.get("/library", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/library/index.html"


def test_levels_index_and_api():
    response = client.get("/levels/index.html")
    assert response.status_code == 200
    for name in ("Fidra", "Didra", "Sidra", "Asidra", "Kadria", "Daria"):
        assert name in response.text
    assert "Keter+1" in response.text
    assert "Keter+6" in response.text
    assert "A Taxonomia" in response.text

    api = client.get("/api/levels")
    assert api.status_code == 200
    payload = api.json()
    assert payload["total"] == 6
    assert payload["count"] == 6
    assert payload["items"][0]["name"] == "Fidra"
    assert payload["items"][-1]["name"] == "Daria"

    detail = client.get("/api/levels/Daria")
    assert detail.status_code == 200
    assert detail.json()["tier"] == "Keter+6"


def test_levels_redirect():
    response = client.get("/levels", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/levels/index.html"


def test_simple_scps_index_and_api():
    response = client.get("/scp-7k/index.html")
    assert response.status_code == 200
    assert "SCP-3101" in response.text
    assert "SCP-7100" in response.text
    assert "7000" in response.text
    assert "data-scp7k-grid" in response.text
    assert "scp7k.js" in response.text

    api = client.get("/api/simple-scps", params={"limit": 5000})
    assert api.status_code == 200
    payload = api.json()
    assert payload["total"] == 4000
    assert payload["count"] == 4000
    assert payload["items"][0]["id"] == "3101"
    assert payload["items"][-1]["id"] == "7100"

    filtered = client.get("/api/simple-scps", params={"class": "apollyon", "limit": 5000})
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 80

    detail = client.get("/api/simple-scps/3101")
    assert detail.status_code == 200
    assert detail.json()["title"] == "Arany Kapu"


def test_simple_scps_redirect():
    response = client.get("/scp-7k", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/scp-7k/index.html"


def test_council_index_and_detail():
    response = client.get("/council/index.html")
    assert response.status_code == 200
    for code in ("O3", "O5", "O7", "O9", "O11"):
        assert code in response.text
    assert "Öt tanács" in response.text

    detail = client.get("/council/o3.html")
    assert detail.status_code == 200
    assert "O3 Tanács" in detail.text
    assert "Külső kapcsolatok" in detail.text


def test_council_alias_redirects():
    response = client.get("/council/O3", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/council/o3.html"


def test_dimension_index_and_detail():
    response = client.get("/dimension/index.html")
    assert response.status_code == 200
    assert "SCP-1001" in response.text
    assert "SCP-1010" in response.text
    assert "SCP-3011" in response.text
    assert "SCP-3021" in response.text
    assert "SCP-3100" in response.text
    assert "O9 Tanács" in response.text

    detail = client.get("/dimension/scp-1001.html")
    assert detail.status_code == 200
    assert "A Tükörkapu" in detail.text
    assert "INTERDIMENSIONÁLIS" in detail.text

    new_detail = client.get("/dimension/scp-3011.html")
    assert new_detail.status_code == 200
    assert "A Hangkút" in new_detail.text

    last_detail = client.get("/dimension/scp-3100.html")
    assert last_detail.status_code == 200
    assert "A jövőbeli Töréspont" in last_detail.text


def test_dimension_alias_redirects():
    response = client.get("/dimension/1001", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/dimension/scp-1001.html"

    response = client.get("/dimension/scp-1010", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/dimension/scp-1010.html"

    response = client.get("/dimension/3011", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/dimension/scp-3011.html"

    response = client.get("/dimension/scp-3020", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/dimension/scp-3020.html"

    response = client.get("/dimension/3021", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/dimension/scp-3021.html"

    response = client.get("/dimension/scp-3100", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/dimension/scp-3100.html"


def test_council_api():
    response = client.get("/api/council")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 5
    assert payload["count"] == 5
    assert all(item["code"] in {"O3", "O5", "O7", "O9", "O11"} for item in payload["items"])

    detail = client.get("/api/council/O9")
    assert detail.status_code == 200
    assert detail.json()["domain"] == "Interdimensionális ügyek"


def test_dimension_api():
    response = client.get("/api/dimension", params={"limit": 100})
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 100
    assert payload["count"] == 100

    filtered = client.get("/api/dimension", params={"class": "safe"})
    assert filtered.status_code == 200
    filtered_payload = filtered.json()
    assert filtered_payload["total"] == 25
    assert all(
        item["object_class"] == "Safe" for item in filtered_payload["items"]
    )

    detail = client.get("/api/dimension/1001")
    assert detail.status_code == 200
    assert detail.json()["title"] == "A Tükörkapu"
    assert detail.json()["url"] == "/dimension/scp-1001.html"

    new_detail = client.get("/api/dimension/3011")
    assert new_detail.status_code == 200
    assert new_detail.json()["title"] == "A Hangkút"
    assert new_detail.json()["url"] == "/dimension/scp-3011.html"

    last_detail = client.get("/api/dimension/3100")
    assert last_detail.status_code == 200
    assert last_detail.json()["title"] == "A jövőbeli Töréspont"
    assert last_detail.json()["url"] == "/dimension/scp-3100.html"


def test_dimension_api_404():
    response = client.get("/api/dimension/9999")
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/json")


def test_api_404_is_json():
    response = client.get("/api/scps/1001")
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/json")


def test_html_404():
    response = client.get("/scp/1001")
    assert response.status_code == 404
    assert "404" in response.text
