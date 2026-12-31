#!/usr/bin/env python3
"""wefb.uz nazoratchisi.

Har soatda ma'lumot yangilangandan keyin ishlaydi va quyidagilarni tekshiradi:
  - har bir bo'limning sanasi (valyuta, oltin, aksiyalar, banklar) eskirmaganmi;
  - sanalar to'g'ri formatdami (kk.oo.yyyy) va kelajakdagi sana emasmi;
  - kurslar mantiqiymi (manfiy, nol yoki g'ayrioddiy sakrash yo'qmi);
  - sahifalarda yil qo'lda yozib qo'yilmaganmi (yil har doim avtomatik bo'lishi kerak).

Natija data/health.json ga yoziladi. Jiddiy muammo bo'lsa, ish jarayoni
"xato" bilan tugaydi — GitHub egasiga (wefbank@gmail.com) xat yuboradi.
Eskirgan bo'lim saytda o'zi yashiriladi yoki ogohlantirish bilan ko'rsatiladi.
"""
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TZ = timezone(timedelta(hours=5))
NOW = datetime.now(TZ)
TODAY = NOW.date()

# bo'lim: ruxsat etilgan eng katta yoshi (kun). Bayram va dam olish kunlari hisobga olingan.
MAX_AGE = {"currency": 5, "gold": 10, "stocks": 12, "banks": 2}


def pdate(s):
    try:
        return datetime.strptime(s[:10], "%d.%m.%Y").date()
    except Exception:
        return None


def main():
    problems, warnings = [], []
    path = os.path.join(ROOT, "data", "markets.json")
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        problems.append(f"markets.json o'qilmadi: {e}")
        d = {}

    up = d.get("updated", "")
    m = re.match(r"(\d{2}\.\d{2}\.\d{4}) (\d{2}):(\d{2})$", up)
    if not m:
        problems.append(f"'updated' noto'g'ri: {up!r}")
    else:
        t = datetime.strptime(up, "%d.%m.%Y %H:%M").replace(tzinfo=TZ)
        if NOW - t > timedelta(hours=3):
            problems.append(f"ma'lumot {up} dan beri yangilanmagan")

    for key, days in MAX_AGE.items():
        sec = d.get(key)
        if not sec:
            (problems if key == "currency" else warnings).append(f"{key}: bo'lim yo'q")
            continue
        dt = pdate(sec.get("date", ""))
        if not dt:
            problems.append(f"{key}: sana noto'g'ri: {sec.get('date')!r}")
            continue
        if dt > TODAY + timedelta(days=1):
            problems.append(f"{key}: kelajakdagi sana {sec['date']}")
        age = (TODAY - dt).days
        if age > days:
            (problems if key == "currency" else warnings).append(f"{key}: sana eskirgan ({sec['date']}, {age} kun)")
        if not sec.get("items"):
            (problems if key == "currency" else warnings).append(f"{key}: ro'yxat bo'sh")

    cur = {c["ccy"]: c for c in d.get("currency", {}).get("items", [])}
    for k in ("USD", "EUR", "RUB"):
        c = cur.get(k)
        if not c or c.get("rate", 0) <= 0:
            problems.append(f"{k} kursi yo'q yoki noto'g'ri")
        elif c.get("rate") and abs(c.get("diff", 0)) > 0.1 * c["rate"]:
            warnings.append(f"{k}: bir kunda 10% dan ortiq o'zgarish ({c['diff']})")

    # aksiyalar nazoratchisi: birja ro'yxati, yangi/chiqarilgan kompaniyalar, narxlar
    st = d.get("stocks", {})
    lc = st.get("listing_checked", "")
    try:
        lct = datetime.strptime(lc, "%d.%m.%Y %H:%M").replace(tzinfo=TZ)
        if NOW - lct > timedelta(days=2):
            warnings.append(f"aksiyalar: birja ro'yxati {lc} dan beri tekshirilmadi")
    except Exception:
        warnings.append("aksiyalar: birja ro'yxati hali tekshirilmagan")
    for ev in st.get("events", []):
        evt = pdate(ev.get("d", ""))
        if evt and (TODAY - evt).days <= 1:
            what = "yangi kompaniya qo'shildi" if ev.get("e") == "new" else "kompaniya ro'yxatdan chiqarildi"
            warnings.append(f"aksiyalar: {what}: {ev.get('t')} {ev.get('n')}")
    items = st.get("items", [])
    if items:
        priced = [x for x in items if x.get("p")]
        if len(priced) < 0.5 * len(items):
            warnings.append(f"aksiyalar: narxi bor {len(priced)} / {len(items)} — narxlar to'liq yangilanmagan")
        for x in items:
            if x.get("p") is not None and x["p"] <= 0:
                problems.append(f"aksiya {x['t']}: narx noto'g'ri ({x['p']})")
            xd = pdate(x.get("d", "")) if x.get("d") else None
            if xd and xd > TODAY + timedelta(days=1):
                problems.append(f"aksiya {x['t']}: kelajakdagi sana {x['d']}")

    for b in d.get("banks", {}).get("items", []):
        for k, (buy, sell) in b.get("r", {}).items():
            if buy > sell:
                problems.append(f"{b['n']} {k}: sotib olish sotishdan katta")

    # sahifalarda yil qo'lda yozilmaganini tekshirish
    for rel in ("index.html", "ru/index.html", "en/index.html", "moliya/index.html", "ru/moliya/index.html", "en/moliya/index.html"):
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            warnings.append(f"{rel}: topilmadi")
            continue
        s = open(p, encoding="utf-8").read()
        if 'id="yr"' not in s:
            problems.append(f"{rel}: pastki qismdagi yil avtomatik emas")

    if d.get("errors"):
        warnings.append("manba xatolari: " + json.dumps(d["errors"], ensure_ascii=False)[:600])

    rep = {"checked": NOW.strftime("%d.%m.%Y %H:%M"), "ok": not problems, "problems": problems, "warnings": warnings}
    json.dump(rep, open(os.path.join(ROOT, "data", "health.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
