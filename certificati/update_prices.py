"""Aggiorna certificati/prices.json con il prezzo di riferimento EuroTLX
letto dalle schede di Borsa Italiana. Se una lettura fallisce, resta il
valore precedente (marcato con la sua data)."""
import json, re, html, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ISINS = ["CH1571740674", "CH1525083486"]
URL = "https://www.borsaitaliana.it/borsa/cw-e-certificates/eurotlx/scheda/{}-ETLX.html?lang=it"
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

def field(txt, label):
    m = re.search(re.escape(label) + r"\s*" + NUM, txt)
    return to_float(m.group(1)) if m else None

def main():
    data = json.loads(OUT.read_text()) if OUT.exists() else {"items": {}}
    now = datetime.now(timezone.utc).isoformat(timespec="minutes")
    for isin in ISINS:
        item = data["items"].setdefault(isin, {})
        try:
            txt = fetch_text(URL.format(isin))
            ref = field(txt, "Prezzo di riferimento")
            last = field(txt, "Prezzo ultimo contratto")
            if ref:
                item.update(ref=ref, refFetched=now)
            if last:
                item.update(last=last)
            print(isin, ref, last)
        except Exception as e:  # tiene il dato precedente
            print(isin, "errore", e)
    data["updated"] = now
    OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    main()
