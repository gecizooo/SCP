# SCP Entitásarchívum

Statikus, teljesen összelinkelt HTML-archívum 1000 SCP-entitásdokumentumhoz és 100 mobilis feladatcsoporthoz.

## Mit tartalmaz?

- **`index.html`** – nyitóoldal keresővel, sorozatszűrővel és az összes SCP kártyájával.
- **`scp/scp-001.html` … `scp/scp-1000.html`** – minden azonosítóhoz külön, önálló dokumentumoldal.
- **`mtf/index.html`** – az MTF-archívum kereshető, kategóriaszűrős áttekintője.
- **`mtf/<kod>.html`** – 100 önálló MTF-dosszié.
- **`404.html`** – saját hibaoldal.
- **`assets/styles.css`** – a teljes vizuális rendszer.
- **`assets/app.js`** – SCP-keresés, szűrés, linkmásolás, nyomtatás, olvasási folyamatjelző.
- **`assets/mtf.js`** – az MTF-index keresése és kategóriaszűrése.
- **`data/scps.json`** – az SCP-tartalom forrásfájlja.
- **`data/mtf.json`** – a 100 MTF-dosszié forrásfájlja.
- **`build.py`** – az oldalak újragenerálása a JSON-fájlokból.
- **`app.py` / `run_server.sh`** – FastAPI webalkalmazás a generált oldalakhoz és a JSON API-hoz.
- **Kétnyelvű SCP-vázlat** – objektumosztály, tárolási eljárás, leírás, viselkedés, megjegyzés és kapcsolódó dokumentumok.
- **`admin.py` / `run_admin.sh`** – Kivy asztali admin felület az SCP-k szerkesztéséhez, beépített cikk sablonnal.

## Megnyitás

Legegyszerűbb esetben nyisd meg az `index.html` fájlt böngészőben. Minden oldal és minden belső hivatkozás relatív útvonalat használ, így szerver nélkül, `file://` módban is működik.

Ha inkább helyi szervert szeretnél:

```bash
cd scp-entitas-archivum
python3 -m http.server 9000
```

Ezután nyisd meg: <http://localhost:9000/>

## MTF-archívum

A `mtf/index.html` külön szekciót nyit a 100 mobilis feladatcsoportnak.
A dossziék 20 új szakterületet fednek le a nyelvi és növényzeti anomáliáktól
a mérgeken és rajokon át az álmokig, emlékekig és építészeti jelenségekig.

Minden MTF-dosszié tartalmazza:

- a kódot és a nevet,
- a kategóriát és a szerepet,
- a mottót,
- a jellemző felszerelést,
- az ismert bevetési jelentéseket,
- az alapítás évét, a létszámot, a veszteséget és a státuszt.

Az MTF-index kódra, névre, kategóriára, felszerelésre és műveletre is
kereshető; a kategóriák külön gombokkal szűrhetők. Az SCP-oldalak tartalma
nem tartalmaz MTF-kereszthivatkozásokat, de a fejlécből és a láblécből az
MTF-szekció bármikor elérhető.

## FastAPI változat

A generált oldalak FastAPI-val is kiszolgálhatók, kiegészítve egy JSON API-val.

A szükséges csomagok:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Indítás:

```bash
./run_server.sh
```

vagy:

```bash
python3 -m uvicorn app:app --host 0.0.0.0 --port 9000
```

Ezután:

- <http://localhost:9000/> – SCP-főoldal
- <http://localhost:9000/scp/scp-001.html> – SCP-dosszié
- <http://localhost:9000/mtf/index.html> – MTF-index
- <http://localhost:9000/docs> – automatikus Swagger dokumentáció

Rövid címek is működnek: a `/scp/001` átirányít a `scp-001.html` oldalra,
a `/mtf/Lexicon-1` pedig a `lexicon-1.html` dossziéra. A `/mtf` cím a
`/mtf/index.html` oldalra irányít.

Fontosabb API-végpontok:

| Végpont | Leírás |
|---------|--------|
| `GET /api/health` | Állapot és darabszámok |
| `GET /api/scps` | SCP-keresés: `q`, `series`, `limit`, `offset` |
| `GET /api/scps/001` | Egy SCP teljes adatai |
| `GET /api/mtf` | MTF-keresés: `q`, `category`, `limit`, `offset` |
| `GET /api/mtf/Lexicon-1` | Egy MTF teljes dossziéja |

A HTML-oldalak a `build.py` által generált fájlokból származnak, ezért adatváltozás
után futtasd a `python3 build.py` parancsot (az admin ezt mentéskor automatikusan
megteszi). Az API közvetlenül a `data/scps.json` és `data/mtf.json` fájlokból
olvas.

## Admin felület (Kivy)

A teljes archívum asztali alkalmazásból is szerkeszthető. Az admin a
`data/scps.json`-t kezeli, mentéskor automatikusan újragenerálja a statikus
oldalakat, és előtte biztonsági másolatot készít.

Telepítés és indítás:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
./run_admin.sh
```

A felület főbb részei:

- **Bal oldali archívumlista** – azonosító, cím vagy szöveg alapján kereshető.
- **Szerkesztő** – azonosító, cím, leírás és soronkénti felsorolások.
- **SCP-cikk sablon** – a „Sablon” gombbal vagy új dokumentum létrehozásakor
  beilleszthető a szabványos vázlat: objektumosztály, tárolási eljárás,
  leírás, viselkedés, megjegyzés és kapcsolódó dokumentumok.
- **Élő előnézet** – a főoldali kártya kinézete a gépelés közben frissül.
- **Mentés + generálás** – ellenőrzi az azonosítót és a címet, menti a JSON-t,
  majd lefuttatja a `build.py`-t. A mentés előtti állapot a
  `data/scps.backup.json` fájlba kerül. Kézi visszaállításhoz a
  `data/scps.backup-89-before-tstds.json` (89 bejegyzés), a
  `data/scps.backup-263-before-expand.json` (a kidolgozás előtti 263),
  a `data/scps.backup-263-before-rewrite.json` (a leírások újraírása előtti),
  a `data/scps.backup-263-before-cleanup.json` (a régi felsorolások
  eltávolítása előtti) és a `data/scps.backup-263-before-500.json`
  (az 500-ra bővítés előtti), a `data/scps.backup-500-before-enrich.json`
  (az új bejegyzések szövegeinek egyedivé tétele előtti) és a
  `data/scps.backup-500-before-1000.json` (az 1000-re bővítés előtti)
  állapotok is megmaradtak.
- **Előnézet böngészőben** – mentés után megnyitja az adott SCP generált oldalát.
- **Törlés** – megerősítés után eltávolítja a bejegyzést, majd újragenerál.

Billentyűparancsok az adminban:

| Billentyű | Művelet |
|-----------|---------|
| `Ctrl+S` | Mentés és generálás |
| `Ctrl+N` | Új SCP létrehozása sablonnal |
| `Ctrl+F` | Keresésmező fókuszálása |
| `F5` | Oldalak újragenerálása mentett adatokból |

A sablon szövegei az `admin_model.py` `TEMPLATE_DESCRIPTION` és
`TEMPLATE_BULLETS` állandóiban szerkeszthetők.

Tesztelés:

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest tests/ -q
```

## Hogyan működik a linkelés?

A generátor minden szinten külön oldalra mutató hivatkozásokat készít:

1. **Főoldali kártyák** – a kártya teljes felülete az adott SCP saját oldalára visz.
2. **Szövegen belüli hivatkozások** – a `description` és `bullets` mezőkben szereplő összes `SCP-XXX` automatikusan a megfelelő dokumentumra linkel.
3. **Kimenő és bejövő hivatkozások** – a részoldal oldalsávja kiszámolja, mely dokumentumokra hivatkozik az adott bejegyzés, és melyek hivatkoznak rá vissza.
4. **Előző / következő dokumentum** – minden oldal alján lapozható.
5. **Archívumtérkép** – minden részoldalon megtalálható mind az 1000 azonosító, közvetlen linkkel.
6. **Morzsamenü, fejléc, lábléc** – szintén a megfelelő oldalakra mutatnak.

A generálás után a linkek ellenőrizhetők; a jelenlegi buildben nincs törött belső hivatkozás, és 2039 egyedi kereszthivatkozás szerepel az archívumban.

## A bejegyzések szerkezete

Minden dokumentum egységes, kétnyelvű SCP-vázlatot követ:

- **Objektumosztály / Object Class** – Safe, Euclid vagy Keter.
- **Tárolási eljárás / Special Containment Procedures** – magyar és angol leírás.
- **Leírás / Description (EN)** – a magyar bevezető angol összefoglalója.
- **Viselkedés / Behavior** – magyar és angol megfigyelési jegyzetek.
- **Megjegyzés / Notes** – kiegészítő kutatási adatok.
- **Kapcsolódó dokumentumok / Related documents** – tematikusan rokon SCP-k,
  amelyek automatikusan kereszthivatkozássá alakulnak.

A magyar leírás a dokumentum bevezetője, az angol szövegek pedig összefoglaló
jellegűek. A 241 nem manuális bejegyzés magyar leírása 2–4 mondatos, egységes
SCP-stílusú szöveg; a 179–200 közötti 22 bejegyzés külön, kétnyelvű
kidolgozást kapott. A 090–103, 278–500 és 501–1000 közötti azonosítókat generált
bejegyzésekkel töltöttem fel, így az archívum 001–1000-ig folyamatos. A 237
és az 500 új bejegyzés egyedi viselkedés-, megjegyzés- és angol összefoglaló
szöveget kapott; a korábbi 263 bejegyzés tartalma változatlan maradt. A régi, töredékes felsoroláspontokat eltávolítottam, a
201–277 közötti névmezők pedig „Alternatív név / Alternative name” címkével
szerepelnek. A vázlat az admin felület „Sablon” gombjával új bejegyzésekhez is
beszúrható.

## Új SCP hozzáadása

A legegyszerűbb út az admin felület: indítsd el a `./run_admin.sh` parancsot,
kattints az „Új SCP” gombra, töltsd ki a sablont, majd mentsd. A mentés
automatikusan újragenerálja az oldalakat.

Kézi szerkesztéssel is hozzáadható új bejegyzés. Nyisd meg a `data/scps.json`
fájlt, és vegyél fel egy új elemet a `scps` tömbbe:

```json
{
  "id": "1001",
  "title": "Az új entitás címe",
  "description": "Opcionális leírás. Az SCP-001 hivatkozás automatikusan linkelődik.",
  "bullets": [
    "Első felsoroláspont.",
    "Második felsoroláspont, akár SCP-011 hivatkozással."
  ]
}
```

Majd futtasd:

```bash
python3 build.py
```

A generátor:

- létrehozza az új `scp/scp-1001.html` oldalt,
- frissíti a főoldalt, a statisztikákat és az archívumtérképeket,
- újraszámolja a bejövő/kimenő hivatkozásokat,
- újragenerálja az MTF-indexet és mind a 100 dossziét a `data/mtf.json` alapján,
- eltávolítja a már nem létező, korábban generált részoldalakat.

Az azonosító három- vagy négyjegyű, csupa szám legyen. A címek és a szövegek szabadon szerkeszthetők; a HTML-escape-elést és a linkelést a generátor végzi.

## Testreszabás

- **Színek, tipográfia, térközök:** `assets/styles.css` – a fájl elején található `:root` blokk.
- **Oldalcím, alcím, dátum:** `data/scps.json` → `meta`.
- **MTF-tartalom:** `data/mtf.json` – kategóriák és dossziék.
- **Fejléc/lábléc szövegei, kereső, gombok:** `build.py` megfelelő sablonfüggvényei.
- **SCP-keresés viselkedése:** `assets/app.js`.
- **MTF-keresés viselkedése:** `assets/mtf.js`.
- **API és FastAPI oldalak:** `app.py`.
- **Admin megjelenése:** `admin.py` elején a szín- és betűtípus-állandók.
- **Új dokumentum sablonja:** `admin_model.py` → `TEMPLATE_DESCRIPTION`, `TEMPLATE_BULLETS`.

## Projekt szerkezete

```
build.py         – statikus oldalgenerátor (SCP + MTF)
app.py           – FastAPI webalkalmazás és JSON API
run_server.sh    – FastAPI szerver indítása
admin.py         – Kivy asztali admin felület
admin_model.py   – admin adatkezelő mag (mentés, validálás, sablon, build)
run_admin.sh     – admin indítása
data/scps.json   – az SCP-archívum forrásadatai
data/mtf.json    – a 100 MTF-dosszié forrásadatai
assets/          – CSS, JavaScript, favicon
scp/             – generált SCP-dokumentumoldalak
mtf/             – generált MTF-index és dossziék
index.html       – generált SCP-főoldal
404.html         – generált hibaoldal
tests/           – adat-, API- és admin egységtesztek
```

## Publikálás

A teljes mappa statikus, ezért bármilyen statikus tárhelyre feltölthető:

- GitHub Pages,
- Netlify,
- Cloudflare Pages,
- egyszerű Apache/Nginx könyvtár.

FastAPI-val saját szerveren is futtatható:

```bash
./run_server.sh
```

A `404.html` fájlt érdemes a tárhely saját 404-oldalaként beállítani.

## Megjegyzés

Ez egy rajongói archívum, nem hivatalos SCP Foundation-kiadvány. A szövegek a felhasználó által megadott tartalom alapján, változatlan formában kerültek feldolgozásra; a megjelenítés csak a kis- és nagybetűs kezdést, a linkelést és az oldalszerkezetet érinti.
