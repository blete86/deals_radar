import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "deals.json"
USER_AGENT = "PSDealsRadarBot/1.0 (https://github.com/blete86/deals_radar)"

ALLOWED_STORES = {
    "amazon": "Amazon España",
    "mediamarkt": "MediaMarkt",
    "media markt": "MediaMarkt",
    "carrefour": "Carrefour",
    "el corte inglés": "El Corte Inglés",
    "el corte ingles": "El Corte Inglés",
    "pccomponentes": "PcComponentes",
    "alcampo": "Alcampo",
}


def detect_retail_store(text: str) -> str:
    low = text.lower()
    for key, label in ALLOWED_STORES.items():
        if key in low:
            return label
    if "ps store" in low or "playstation store" in low or "digital" in low:
        return "EXCLUDE_DIGITAL"
    return "Chollometro"


def fetch_wikipedia_cover(title: str) -> str:
    clean = re.sub(r"\s+(Limited|Deluxe|Gold|Complete|Remake|Edición.*|Edition.*)$", "", title, flags=re.I).strip()
    query = urllib.parse.quote(clean)
    api_url = f"https://en.wikipedia.org/w/api.php?action=query&generator=search&gsrsearch={query}%20video%20game&gsrlimit=1&prop=pageimages&pithumbsize=500&format=json"
    req = urllib.request.Request(api_url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            pages = data.get("query", {}).get("pages", {})
            for page in pages.values():
                thumb = page.get("thumbnail", {}).get("source")
                if thumb:
                    return thumb
    except Exception:
        pass
    return ""


def is_valid_image_url(url: str) -> bool:
    if not url or not url.startswith("http"):
        return False
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=6) as resp:
            return resp.status == 200 and "image" in resp.headers.get("Content-Type", "")
    except Exception:
        return False


def fetch_chollometro_rss(limit: int = 12) -> list:
    rss_url = "https://www.chollometro.com/rss/grupo/playstation"
    req = urllib.request.Request(rss_url, headers={"User-Agent": USER_AGENT})
    new_items = []
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            xml_data = resp.read()
        root = ET.fromstring(xml_data)
        for item in root.findall("./channel/item")[:limit]:
            title_el = item.find("title")
            link_el = item.find("link")
            if title_el is None or link_el is None:
                continue
            raw_title = (title_el.text or "").strip()
            link = (link_el.text or "").strip()

            store = detect_retail_store(raw_title)
            if store == "EXCLUDE_DIGITAL":
                continue

            price_match = re.search(r"(\d+[.,]?\d*)\s*€", raw_title)
            price = float(price_match.group(1).replace(",", ".")) if price_match else 19.99
            slug = re.sub(r"[^a-z0-9]+", "-", raw_title.lower()).strip("-")[:45]
            platform = "PS4" if "ps4" in raw_title.lower() and "ps5" not in raw_title.lower() else "PS5"
            cover = fetch_wikipedia_cover(raw_title)

            entry = {
                "id": f"chollo-{slug}",
                "title": raw_title[:68],
                "platform": platform,
                "category": "deals",
                "format": "Físico",
                "store": store,
                "price": price,
                "regularPrice": round(price * 2.1, 2),
                "genre": "Oferta Tienda",
                "note": f"Oferta detectada en {store} a través del radar diario.",
                "url": link,
                "palette": ["#1e293b", "#38bdf8", "#090d16"],
            }
            if cover:
                entry["cover"] = cover
            new_items.append(entry)
    except Exception as e:
        print(f"Aviso RSS Chollometro: {e}")
    return new_items


def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"No se encuentra {DATA_FILE}")

    with DATA_FILE.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    # Filtrar cualquier oferta residual de PS Store
    items = [i for i in payload.get("items", []) if i.get("store") != "PS Store"]
    existing_ids = {i["id"] for i in items}

    # Incorporar nuevas ofertas físicas de tiendas españolas desde Chollometro RSS
    for deal in fetch_chollometro_rss(limit=10):
        if deal["id"] not in existing_ids:
            items.insert(0, deal)
            existing_ids.add(deal["id"])

    # Verificar que todas las portadas respondan o buscar reemplazo automático
    for item in items:
        current_cover = item.get("cover", "")
        if not current_cover or not is_valid_image_url(current_cover):
            found = fetch_wikipedia_cover(item["title"])
            if found:
                item["cover"] = found
            else:
                item.pop("cover", None)

    payload["items"] = items[:36]
    payload["lastUpdated"] = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"Actualización completada: {len(payload['items'])} juegos físicos y PS Plus.")


if __name__ == "__main__":
    main()
