#!/usr/bin/env python3
"""Banklar sahifalarini sinov uchun yuklab saqlaydi (bir martalik tekshiruv)."""
import os, json, urllib.request, ssl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "probe")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
URLS = {
 "nbu_json": "https://nbu.uz/uz/exchange-rates/json/",
 "nbu_page": "https://nbu.uz/jismoniy-shaxslar-valyutalar-kursi",
 "kapital": "https://kapitalbank.uz/uz/services/exchange-rates/",
 "kapital_home": "https://kapitalbank.uz/uz/",
 "hamkor": "https://hamkorbank.uz/uz/exchange-rate/",
 "hamkor_home": "https://hamkorbank.uz/uz/",
 "ipak": "https://ipakyulibank.uz/physical/valyuta-ayirboshlash",
 "ipak_home": "https://ipakyulibank.uz/",
 "sqb": "https://sqb.uz/uz/individuals/exchange-money/",
 "sqb_home": "https://sqb.uz/uz/",
 "agro": "https://agrobank.uz/uz/person/exchange_rates",
 "agro_home": "https://agrobank.uz/uz",
 "aloqa": "https://aloqabank.uz/uz/",
 "xalq": "https://xb.uz/uz",
 "asaka": "https://asakabank.uz/uz/physical-persons/home",
 "asaka_home": "https://asakabank.uz/uz",
 "infin": "https://infinbank.com/uz/private/exchange-rates/",
 "infin_home": "https://infinbank.com/uz/",
 "trust": "https://trustbank.uz/uz/services/exchange-rates/",
 "trust_home": "https://trustbank.uz/uz/",
 "davr": "https://davrbank.uz/uz/exchange-rate",
 "davr_home": "https://davrbank.uz/uz",
 "anor": "https://anorbank.uz/uz/",
 "tenge": "https://tengebank.uz/uz/exchange-rates",
 "tenge_home": "https://tengebank.uz/uz",
 "brb": "https://brb.uz/uz/",
 "aab": "https://aab.uz/uz/",
 "ofb": "https://ofb.uz/uz/",
 "turon": "https://turonbank.uz/uz/",
 "hayot": "https://hayotbank.uz/uz/",
 "mkbank": "https://mkbank.uz/uz/",
 "garant": "https://garantbank.uz/uz/",
 "universal": "https://universalbank.uz/uz/",
 "ziraat": "https://ziraatbank.uz/uz/",
 "octobank": "https://octobank.uz/uz/",
 "poytaxt": "https://poytaxtbank.uz/uz/",
 "apex": "https://apexbank.uz/uz/",
 "madad": "https://madadinvestbank.uz/uz/",
 "smart": "https://smartbank.uz/uz/",
}
os.makedirs(OUT, exist_ok=True)
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
rep = {}
for k, u in URLS.items():
    try:
        req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "uz,ru;q=0.8,en;q=0.5", "Accept": "text/html,application/json,*/*"})
        with urllib.request.urlopen(req, timeout=25, context=ctx) as r:
            b = r.read(); st = r.status; fu = r.geturl()
        t = b.decode("utf-8", "replace")
        open(os.path.join(OUT, k + ".html"), "w", encoding="utf-8").write(t)
        rep[k] = {"status": st, "len": len(t), "url": fu, "usd": t.count("USD"), "kurs": t.lower().count("kurs")}
    except Exception as e:
        rep[k] = {"error": f"{type(e).__name__}: {e}"[:200]}
json.dump(rep, open(os.path.join(OUT, "_report.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(rep, ensure_ascii=False, indent=1))
