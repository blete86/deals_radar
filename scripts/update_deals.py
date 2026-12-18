import json
from datetime import datetime, timezone
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "deals.json"


def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"No se encuentra {DATA_FILE}")

    with DATA_FILE.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    # Actualiza la marca temporal diaria para que el frontend refleje la última revisión
    payload["lastUpdated"] = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

    # Aquí puedes añadir tus propios scrapers o feeds RSS (ej. Chollometro, PS Store API, Idealo)
    # y hacer append/merge sobre payload["items"].

    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"Catálogo actualizado correctamente ({len(payload.get('items', []))} juegos).")


if __name__ == "__main__":
    main()
