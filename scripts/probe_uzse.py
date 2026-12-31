#!/usr/bin/env python3
"""uzse.uz sinovi (2-bosqich, vaqtinchalik)."""
import os, json, ssl, time, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "probe")
os.makedirs(OUT, exist_ok=True)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
U = {
 "t1": "https://uzse.uz/trade_results?mkt_id=STK&begin=16.12.2026&end=30.12.2026&locale=uz",
 "t2": "https://uzse.uz/trade_results?mkt_id=STK&begin=16.12.2026&end=30.12.2026&page=2&locale=uz",
 "t3": "https://uzse.uz/trade_results?mkt_id=STK&begin=30.12.2026&end=30.12.2026&locale=uz",
 "ex": "https://uzse.uz/isu_infos/export?",
 "d1": "https://uzse.uz/isu_infos/UZ7054570005/detail",
 "s1": "https://uzse.uz/isu_infos/STK?isu_cd=UZ7054570005&locale=uz",
}
rep = {}
for k, u in U.items():
    for i in range(3):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "uz,ru;q=0.8"})
            with urllib.request.urlopen(req, timeout=40, context=ctx) as r:
                b = r.read(); rep[k] = {"url": u, "status": r.status, "type": r.headers.get("Content-Type"), "len": len(b)}
                open(os.path.join(OUT, k + (".xlsx" if b[:2] == b"PK" else ".html")), "wb").write(b)
            break
        except Exception as e:
            rep[k] = {"url": u, "err": f"{type(e).__name__}: {e}"}; time.sleep(3)
json.dump(rep, open(os.path.join(OUT, "_report2.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(rep, ensure_ascii=False, indent=1))
