#!/usr/bin/env python3
"""wefb.uz uchun bozor ma'lumotlari: valyuta kurslari, oltin quymalar, aksiyalar.

Manbalar (faqat rasmiy):
  - O'zbekiston Respublikasi Markaziy banki: https://cbu.uz
  - "Toshkent" Respublika fond birjasi: https://uzse.uz
  - Tijorat banklarining o'z rasmiy saytlari (naqd valyuta kurslari)

Natija: data/markets.json. Biror manba ishlamasa, o'sha bo'lim uchun
oldingi muvaffaqiyatli ma'lumot saqlanib qoladi.
"""
import html as htmlmod
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "markets.json")
RAW = os.path.join(ROOT, "data", "raw")
TZ = timezone(timedelta(hours=5))
UA = "Mozilla/5.0 (compatible; wefb.uz bozor ma'lumotlari)"

PRIORITY = ["UZTL", "HMKB", "UZMK", "AGMK", "AGMKP", "KVTS", "MCBA", "BRBN", "AGBA", "UZPN", "KSCM", "UZMT", "IPTB", "SQBN", "UNVB", "KFSK", "BIOK", "UZAL"]
CCY_ORDER = ["USD", "EUR", "RUB", "GBP", "CNY", "KZT", "TRY", "AED", "JPY", "CHF", "KRW", "KGS", "TJS"]


def get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "uz,ru;q=0.8"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def num(s):
    m = re.search(r"\d[\d\s\u00a0]*(?:[.,]\d+)?", s or "")
    if not m:
        return None
    t = re.sub(r"[\s\u00a0]", "", m.group(0)).replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def fetch_currency():
    data = json.loads(get("https://cbu.uz/uz/arkhiv-kursov-valyut/json/"))
    items = []
    for d in data:
        items.append({
            "ccy": d["Ccy"],
            "code": d["Code"],
            "nominal": int(d["Nominal"]),
            "rate": float(d["Rate"]),
            "diff": float(d["Diff"]),
            "uz": d["CcyNm_UZ"],
            "ru": d["CcyNm_RU"],
            "en": d["CcyNm_EN"],
        })
    order = {c: i for i, c in enumerate(CCY_ORDER)}
    items.sort(key=lambda x: (order.get(x["ccy"], 999), x["ccy"]))
    return {"date": data[0]["Date"], "source": "cbu.uz", "items": items}


def strip_tags(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", htmlmod.unescape(s)).strip()


def fetch_gold():
    page = get("https://cbu.uz/uz/banknotes-coins/gold-bars/prices/")
    save_raw("cbu_gold.html", page)
    items = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page, flags=re.S | re.I):
        cells = [strip_tags(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, flags=re.S | re.I)]
        if len(cells) < 3:
            continue
        m = re.match(r"^(\d+)\s*(gr|g|гр)", cells[0], flags=re.I)
        if not m:
            continue
        vals = [num(c) for c in cells[1:]]
        vals = [v for v in vals if v]
        if len(vals) >= 2:
            items.append({"g": int(m.group(1)), "sale": vals[0], "buy": vals[1]})
    tpos = page.find("<table")
    dates = re.findall(r"(\d{2}\.\d{2}\.\d{4})", page[:tpos] if tpos > 0 else page)
    if not items:
        raise ValueError("oltin jadvali topilmadi")
    return {"date": dates[-1] if dates else "", "source": "cbu.uz", "items": items}


def fetch_stocks():
    page = get("https://uzse.uz/")
    save_raw("uzse_home.html", page)
    today = datetime.now(TZ).date()
    seen, items, last_date = set(), [], None
    for block in page.split('class="ticker-item"')[1:]:
        tm = re.search(r'class="ticker-short">\s*([A-Z0-9]+)\s*<', block)
        if not tm or tm.group(1) in seen:
            continue
        title = re.search(r'<a [^>]*href="(/isu_infos/STK\?isu_cd=[A-Z0-9]+)"[^>]*>(.*?)</a>', block, flags=re.S)
        dm = re.search(r'datetime-value">\s*(\d{2}\.\d{2}\.\d{4})', block)
        cur = re.search(r'price-current.*?price-value">\s*([\d\s\u00a0.,]+)', block, flags=re.S)
        if not (dm and cur):
            continue
        d = datetime.strptime(dm.group(1), "%d.%m.%Y").date()
        if (today - d).days > 10:  # eskirgan bitimlar ko'rsatilmaydi
            continue
        price = num(cur.group(1))
        if not price:
            continue
        name = ""
        if title:
            name = strip_tags(title.group(2))
            name = re.sub(r"^[A-Z0-9]+\s*", "", name).strip("() ")
            name = re.sub(r"\s+", " ", name.replace("<", "").replace(">", "")).strip()
        seen.add(tm.group(1))
        items.append({"t": tm.group(1), "n": name, "p": price, "c": None, "d": dm.group(1),
                      "u": "https://uzse.uz" + title.group(1) if title else "https://uzse.uz"})
        last_date = max(last_date or d, d)
    if not items:
        raise ValueError("aksiyalar topilmadi")
    items = [i for i in items if i["p"] >= 1]  # 1 so'mdan arzon (texnik) narxlar ko'rsatilmaydi
    pr = {t: n for n, t in enumerate(PRIORITY)}
    items.sort(key=lambda i: pr.get(i["t"], 999))
    return {"date": last_date.strftime("%d.%m.%Y"), "source": "uzse.uz", "items": items[:20]}


def save_raw(name, text):
    if os.environ.get("SAVE_RAW") == "1":
        os.makedirs(RAW, exist_ok=True)
        with open(os.path.join(RAW, name), "w", encoding="utf-8") as f:
            f.write(text)


def main():
    old = {}
    if os.path.exists(OUT):
        try:
            old = json.load(open(OUT, encoding="utf-8"))
        except Exception:
            old = {}
    out = dict(old)
    errors = {}
    def fetch_stocks_all():
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from fetch_stocks import fetch_stocks as fs
        val, errs = fs()
        if errs:
            errors["stocks_info"] = errs
        return val

    for key, fn in [("currency", fetch_currency), ("gold", fetch_gold), ("stocks", fetch_stocks_all)]:
        try:
            val = fn()
            if val:
                out[key] = val
        except Exception as e:  # oldingi ma'lumot saqlanadi
            errors[key] = f"{type(e).__name__}: {e}"[:300]
    # banklar kurslari (Markaziy bank kursi bilan tekshiriladi)
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from fetch_banks import fetch_banks
        cb = {c["ccy"]: c["rate"] / c["nominal"] for c in out.get("currency", {}).get("items", [])}
        bk = fetch_banks(cb)
        if bk["items"]:
            out["banks"] = {k: v for k, v in bk.items() if k != "errors"}
        if bk["errors"]:
            errors["banks"] = bk["errors"]
    except Exception as e:
        errors["banks"] = f"{type(e).__name__}: {e}"[:300]
    now = datetime.now(TZ).strftime("%d.%m.%Y %H:%M")
    strip = lambda d: {k: v for k, v in d.items() if k not in ("updated", "changed", "errors")}
    if strip(out) != strip(old) or "changed" not in old:
        out["changed"] = now
    out["updated"] = now  # oxirgi muvaffaqiyatli tekshiruv vaqti (sayt "jonli" ekanini ko'rsatadi)
    out["errors"] = errors
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: (len(v["items"]) if isinstance(v, dict) and "items" in v else v) for k, v in out.items()}, ensure_ascii=False))
    if "currency" not in out:
        sys.exit(1)


if __name__ == "__main__":
    main()
