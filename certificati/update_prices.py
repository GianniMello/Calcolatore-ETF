"""Aggiorna certificati/prices.json con il prezzo di riferimento EuroTLX
letto dalle schede di Borsa Italiana. Se una lettura fallisce, resta il
valore precedente (con la sua data)."""
import json, re, html, urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://www.borsaitaliana.it/borsa/"
TITOLI = {
    "CH1571740674": "cw-e-certificates/eurotlx/scheda/CH1571740674-ETLX.html?lang=it",
    "CH1525083486": "cw-e-certificates/eurotlx/scheda/CH1525083486-ETLX.html?lang=it",
    "XS1684385591": "obbligazioni/eurotlx/scheda/XS1684385591-ETLX.html?lang=it",
    "US68389XBE40": "obbligazioni/eurotlx/scheda/US68389XBE40-ETLX.html?lang=it",
}
OUT = Path(__file__).with_name("prices.json")
NUM = r"(\d{1,3}(?:\.\d{3})*,\d+)"

def to_float(s):
    return float(s.replace(".", "").replace(",", "."))

def fetch_text(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "Accept-Language": "it-IT,it;q=0.9"})
    raw = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    txt = re.sub(r"<script.*?</script>|<style.*?</style>", " ", raw, flags=re.S | re.I)
    txt = html.unescape(re.sub(r"<[^>]+>", " ", txt))
    return re.sub(r"\s+", " ", txt)

def main():
    data = json.loads(OUT.read_text()) if OUT.exists() else {"items": {}}
    now = datetime.now(timezone.utc).isoformat(timespec="minutes")
    for isin, path in TITOLI.items():
        item = data["items"].setdefault(isin, {})
        try:
            txt = fetch_text(BASE + path)
            m = re.search(r"Prezzo di riferimento\s*" + NUM, txt)
            d = re.search(r"Data di riferimento\s*(\d{2}/\d{2}/\d{4})", txt)
            if m:
                item.update(ref=to_float(m.group(1)), refFetched=now)
                item["refDate"] = d.group(1) if d else None
            print(isin, item.get("ref"), item.get("refDate"))
        except Exception as e:  # tiene il dato precedente
            print(isin, "errore", e)
    data["updated"] = now
    OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    main()
