#!/usr/bin/env python3
"""wefb.uz uchun bozor ma'lumotlari: valyuta kurslari, oltin quymalar, aksiyalar.

Manbalar (faqat rasmiy):
  - O'zbekiston Respublikasi Markaziy banki: https://cbu.uz
  - "Toshkent" Respublika fond birjasi: https://uzse.uz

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

CCY_ORDER = ["USD", "EUR", "RUB", "GBP", "CNY", "KZT", "TRY", "AED", "JPY", "CHF", "KRW", "KGS", "TJS"]


def get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "uz,ru;q=0.8"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def num(s):
    s = s.replace("\xa0", " ").replace(" ", "").replace(",", "")
    try:
        return float(s)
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
    dm = re.search(r"(\d{2}\.\d{2}\.\d{4})", strip_tags(page))
    if not items:
        raise ValueError("oltin jadvali topilmadi")
    return {"date": dm.group(1) if dm else "", "source": "cbu.uz", "items": items}


def fetch_stocks():
    page = get("https://uzse.uz/")
    save_raw("uzse_home.html", page)
    return None  # tuzilma o'rganilgandan keyin to'ldiriladi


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
    for key, fn in [("currency", fetch_currency), ("gold", fetch_gold), ("stocks", fetch_stocks)]:
        try:
            val = fn()
            if val:
                out[key] = val
        except Exception as e:  # oldingi ma'lumot saqlanadi
            errors[key] = f"{type(e).__name__}: {e}"[:300]
    strip = lambda d: {k: v for k, v in d.items() if k not in ("updated", "errors")}
    if strip(out) != strip(old) or errors != old.get("errors") or "updated" not in old:
        out["updated"] = datetime.now(TZ).strftime("%d.%m.%Y %H:%M")
    out["errors"] = errors
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: (len(v["items"]) if isinstance(v, dict) and "items" in v else v) for k, v in out.items()}, ensure_ascii=False))
    if "currency" not in out:
        sys.exit(1)


if __name__ == "__main__":
    main()
