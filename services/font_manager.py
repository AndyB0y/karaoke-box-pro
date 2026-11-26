import os
import urllib.request
from config import Config

FONTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")

AVAILABLE_FONTS = {
    "dejavu": {
        "id": "dejavu",
        "label": "DejaVu Sans Bold (Clásica)",
        "family": "DejaVu Sans",
        "css_family": "'DejaVu Sans', sans-serif",
        "filename": "DejaVuSans-Bold.ttf",
        "url": Config.FONT_URL,
        "pro_only": False,
    },
    "montserrat": {
        "id": "montserrat",
        "label": "Montserrat ExtraBold (Hormozi)",
        "family": "Montserrat ExtraBold",
        "css_family": "'Montserrat', sans-serif",
        "filename": "Montserrat-ExtraBold.ttf",
        "url": "https://github.com/google/fonts/raw/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf",
        "pro_only": True,
    },
    "anton": {
        "id": "anton",
        "label": "Anton Impact (TikTok Viral)",
        "family": "Anton",
        "css_family": "'Anton', sans-serif",
        "filename": "Anton-Regular.ttf",
        "url": "https://github.com/google/fonts/raw/main/ofl/anton/Anton-Regular.ttf",
        "pro_only": True,
    },
    "poppins": {
        "id": "poppins",
        "label": "Poppins Black (Moderna)",
        "family": "Poppins Black",
        "css_family": "'Poppins', sans-serif",
        "filename": "Poppins-Black.ttf",
        "url": "https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-Black.ttf",
        "pro_only": True,
    },
    "bangers": {
        "id": "bangers",
        "label": "Bangers Comic (Gaming)",
        "family": "Bangers",
        "css_family": "'Bangers', cursive",
        "filename": "Bangers-Regular.ttf",
        "url": "https://github.com/google/fonts/raw/main/ofl/bangers/Bangers-Regular.ttf",
        "pro_only": True,
    },
    "oswald": {
        "id": "oswald",
        "label": "Oswald Bold (Condensada)",
        "family": "Oswald",
        "css_family": "'Oswald', sans-serif",
        "filename": "Oswald-Bold.ttf",
        "url": "https://github.com/google/fonts/raw/main/ofl/oswald/Oswald%5Bwght%5D.ttf",
        "pro_only": True,
    },
}


def resolve_font(font_id: str) -> dict:
    """Devuelve los metadatos y ruta local lista de la fuente solicitada (con fallback seguro)."""
    os.makedirs(FONTS_DIR, exist_ok=True)
    meta = AVAILABLE_FONTS.get(font_id or "dejavu", AVAILABLE_FONTS["dejavu"])

    if meta["id"] == "dejavu":
        if not os.path.exists(Config.FONT_FILE):
            urllib.request.urlretrieve(Config.FONT_URL, Config.FONT_FILE)
        return {**meta, "path": Config.FONT_FILE}

    local_path = os.path.join(FONTS_DIR, meta["filename"])
    if not os.path.exists(local_path):
        try:
            print(f">>> [INFO] Descargando tipografía PRO: {meta['label']}…")
            urllib.request.urlretrieve(meta["url"], local_path)
        except Exception as e:
            print(f">>> [WARN] No se pudo descargar {meta['label']} ({e}), usando DejaVu Sans.")
            return resolve_font("dejavu")

    return {**meta, "path": local_path}