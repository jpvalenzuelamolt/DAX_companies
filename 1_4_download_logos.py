import os
import re
import time
from io import BytesIO
from urllib.parse import urljoin

import duckdb
import requests
from bs4 import BeautifulSoup
import imageio.v3 as iio
from PIL import Image

# Obtener la ruta del directorio donde está este script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Rutas relativas al directorio del script
DB_PATH = os.path.join(BASE_DIR, "data", "dax.duckdb")
LOGO_DIR = os.path.join(BASE_DIR, "logos")

WIKI_URL = "https://en.wikipedia.org/wiki/DAX"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}


def safe_name(ticker: str) -> str:
    return ticker.replace(".", "_")


def absolutize(src: str) -> str:
    if src.startswith("//"):
        return "https:" + src
    if src.startswith("/"):
        return urljoin("https://en.wikipedia.org", src)
    return src


def best_src(img_tag) -> str | None:
    srcset = img_tag.get("srcset")
    if srcset:
        candidates = []
        for part in srcset.split(","):
            part = part.strip()
            if " " in part:
                u, s = part.rsplit(" ", 1)
            else:
                u, s = part, ""
            u = absolutize(u)
            m = re.search(r"(\d+(\.\d+)?)", s)
            score = float(m.group(1)) if m else 0.0
            candidates.append((score, u))
        candidates.sort(reverse=True, key=lambda x: x[0])
        if candidates:
            return candidates[0][1]

    src = img_tag.get("src")
    return absolutize(src) if src else None


def filename_from_thumb(url: str) -> str | None:
    parts = url.split("/")
    if "thumb" not in parts or len(parts) < 3:
        return None
    name = parts[-2]
    return name if "." in name else None


def special_filepath(name: str, width: int = 800) -> str:
    name = name.replace(" ", "_")
    return f"https://en.wikipedia.org/wiki/Special:FilePath/{name}?width={width}"


def get_bytes(url: str, retries: int = 3) -> bytes | None:
    for i in range(retries):
        try:
            r = requests.get(url, headers=HEADERS, timeout=30, allow_redirects=True)
            if r.status_code == 200 and r.content:
                return r.content
        except Exception:
            pass
        time.sleep(1 + i)
    return None


def resize_factor_4(img_arr) -> Image.Image:
    pil = Image.fromarray(img_arr)
    w, h = pil.size
    w2, h2 = max(1, w // 4), max(1, h // 4)
    return pil.resize((w2, h2), resample=Image.LANCZOS)


def main() -> None:
    # Crear la carpeta logos si no existe
    os.makedirs(LOGO_DIR, exist_ok=True)

    con = duckdb.connect(DB_PATH)
    tickers = [r[0] for r in con.execute("SELECT ticker FROM dax").fetchall()]
    con.close()

    html = requests.get(WIKI_URL, headers=HEADERS, timeout=30).text
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table", id="constituents")
    if table is None:
        raise RuntimeError("Wikipedia table id='constituents' not found")

    ticker_to_url = {}
    for tr in table.find_all("tr")[1:]:
        tds = tr.find_all("td")
        if len(tds) < 2:
            continue
        ticker = tds[0].get_text(strip=True)
        img = tds[1].find("img")
        if not ticker or not img:
            continue
        url = best_src(img)
        if url:
            ticker_to_url[ticker] = url

    saved = missing = failed = 0

    for ticker in tickers:
        url = ticker_to_url.get(ticker)
        if not url:
            missing += 1
            continue

        out_path = os.path.join(LOGO_DIR, f"{safe_name(ticker)}_logo.png")

        content = get_bytes(url)
        if content is None:
            name = filename_from_thumb(url)
            if name:
                content = get_bytes(special_filepath(name, width=800))

        if content is None:
            failed += 1
            continue

        try:
            img = iio.imread(BytesIO(content))
            small = resize_factor_4(img)
            small.save(out_path, format="PNG")
            saved += 1
        except Exception:
            failed += 1

    print(f"logos: saved={saved}, missing_url={missing}, failed={failed}")


if __name__ == "__main__":
    main()