import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "deals.json"
USER_AGENT = "PSDealsRadarBot/1.0 (https://github.com/blete86/deals_radar)"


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


def fetch_chollometro_rss(limit: int = 8) -> list:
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
            price_match = re.search(r"(\d+[.,]?\d*)\s*€", raw_title)
            price = float(price_match.group(1).replace(",", ".")) if price_match else 19.99
            slug = re.sub(r"[^a-z0-9]+", "-", raw_title.lower()).strip("-")[:45]
            platform = "PS4" if "ps4" in raw_title.lower() and "ps5" not in raw_title.lower() else "PS5"
            new_items.append({
                "id": f"chollo-{slug}",
                "title": raw_title[:68],
                "platform": platform,
                "category": "deals",
                "format": "Chollo Web",
                "store": "Chollometro",
                "price": price,
                "regularPrice": round(price * 2.1, 2),
                "genre": "Oferta Flash",
                "note": "Detectado automáticamente en el feed de PlayStation de Chollometro España.",
                "url": link,
                "chollometroUrl": link,
                "palette": ["#7c2d12", "#ff6b00", "#090d16"]
            })
    except Exception as e:
        print(f"Aviso RSS Chollometro: {e}")
    return new_items


def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"No se encuentra {DATA_FILE}")

    with DATA_FILE.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    items = payload.get("items", [])
    existing_ids = {i["id"] for i in items}

    # 1. Incorporar últimas alertas de Chollometro sin duplicar
    for deal in fetch_chollometro_rss(limit=6):
        if deal["id"] not in existing_ids:
            items.insert(0, deal)
            existing_ids.add(deal["id"])

    # 2. Completar carátulas reales automáticamente si falta el campo cover
    for item in items:
        if not item.get("cover"):
            cover = fetch_wikipedia_cover(item["title"])
            if cover:
                item["cover"] = cover

    payload["items"] = items[:36]
    payload["lastUpdated"] = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"Actualización completada: {len(payload['items'])} juegos guardados.")


if __name__ == "__main__":
    main()
