"""Fetch raw operator list and release-time pages from PRTS Wiki."""

from pathlib import Path
import urllib.parse
import urllib.request

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
HEADERS = {
    "User-Agent": "JT8-3-Research-Bot/1.0 (https://prts.wiki; research dataset builder)"
}

PAGES = {
    "prts_operator_list.html": "https://prts.wiki/w/" + urllib.parse.quote("干员一览"),
    "prts_release_dates.html": "https://prts.wiki/w/" + urllib.parse.quote("干员上线时间一览"),
}


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for filename, url in PAGES.items():
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=30) as resp:
            content = resp.read()
        out_path = RAW_DIR / filename
        out_path.write_bytes(content)
        print(f"Saved {out_path} ({len(content)} bytes)")


if __name__ == "__main__":
    main()
