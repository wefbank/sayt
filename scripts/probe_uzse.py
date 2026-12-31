#!/usr/bin/env python3
"""uzse.uz sahifalarini sinov uchun saqlaydi (bir martalik)."""
import os, re, json, ssl, time, urllib.request
from urllib.parse import urljoin
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "probe")
os.makedirs(OUT, exist_ok=True)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
def get(u):
    for i in range(3):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "uz,ru;q=0.8"})
            with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except Exception as e:
            err = f"{type(e).__name__}: {e}"; time.sleep(3)
    return None, err
rep = {}
st, home = get("https://uzse.uz/?locale=uz")
rep["home"] = {"status": st, "len": len(home or "")}
open(os.path.join(OUT, "uzse_home.html"), "w").write(home or "")
links = sorted(set(urljoin("https://uzse.uz/", h) for h in re.findall(r'href="([^"#]+)"', home or "") if h.startswith("/") or "uzse.uz" in h))
json.dump(links, open(os.path.join(OUT, "uzse_links.json"), "w"), indent=0)
cands = [l for l in links if re.search(r"isu|list|trade|emit|issuer|market|stock|quot|secur|sector|tarmoq|company|kompan", l, re.I) and "isu_cd=" not in l][:25]
cands += ["https://uzse.uz/isu_infos?locale=uz", "https://uzse.uz/isu_infos/STK?isu_cd=UZ7047110000&locale=uz", "https://uzse.uz/trade_results?locale=uz",
          "https://uzse.uz/trade_results?mkt_id=STK&locale=uz", "https://uzse.uz/listing?locale=uz", "https://uzse.uz/emitents?locale=uz"]
seen = set()
for i, u in enumerate(cands):
    if u in seen: continue
    seen.add(u)
    st, t = get(u)
    name = f"p{i:02d}.html"
    if st: open(os.path.join(OUT, name), "w").write(t)
    rep[name] = {"url": u, "status": st, "len": len(t or ""), "err": None if st else t}
json.dump(rep, open(os.path.join(OUT, "_report.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(rep, ensure_ascii=False, indent=1))
