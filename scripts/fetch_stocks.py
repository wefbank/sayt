#!/usr/bin/env python3
"""Aksiyalar: "Toshkent" Respublika fond birjasi (uzse.uz) dagi barcha aksiyalar.

Ishlash tartibi (har soatda):
  1. Birjaning rasmiy ro'yxati (uzse.uz/isu_infos) o'qiladi. Yangi kompaniya
     qo'shilsa — ro'yxatga kiritiladi, chiqarilsa — olib tashlanadi. Har bir
     o'zgarish data/aksiyalar.json dagi "events" ga sanasi bilan yoziladi.
  2. Narxlar: bosh sahifadagi tezkor lenta + har bir aksiyaning o'z sahifasidan
     oxirgi yopilish narxi. Bir yo'la birjani ortiqcha yuklamaslik uchun har
     soatda eng uzoq tekshirilmagan aksiyalar navbat bilan yangilanadi.
  3. Har bir aksiya sohaga ajratiladi; ro'yxat boshida banklar turadi.
Birja ishlamay qolsa, oxirgi to'g'ri ma'lumot saqlanadi (nazoratchi ogohlantiradi).
"""
import html as htmlmod
import json
import os
import re
import ssl
import time
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, "data", "aksiyalar.json")
TZ = timezone(timedelta(hours=5))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
BASE = "https://uzse.uz"
PER_RUN = 26          # bir soatda nechta aksiya sahifasi tekshiriladi
_CTX = ssl.create_default_context()
_CTX.check_hostname = False
_CTX.verify_mode = ssl.CERT_NONE

SECTORS = ["bank", "ins", "fin", "energy", "metal", "build", "chem", "ind", "trans", "tel", "cons", "other"]
# aniq ma'lum bo'lgan kompaniyalar (tiker bo'yicha)
KNOWN = {
    "bank": "SQBN AGBA IPTB HMKB IPKY ALKB TNBN TRSB UNVB BRBN KPBA MCBA GRBK ORFI ORFIP XKBK INFB INFBP TGBK DRBK",
    "ins": "ALSM KASU TMYS KFSK ARST INSN UZIN",
    "fin": "URTS UZNF UZAL UZML",
    "energy": "UTGA UZNG UZNGP BNGP NGQS UZPN UZGF UZIR ORGS",
    "metal": "UZMK AGMK PLST",
    "build": "KSCM QZSM BECM KVTS EQQU MXUS TGMQ TGPG BTRL",
    "chem": "BIOK DORI FRAZ",
    "ind": "UZMT URGK UTHK USMK UQEQ UTGR",
    "trans": "UTYK UPAT QATT UVGT YRFS UPOS",
    "tel": "UZTL SOLA CLIK PLTG",
    "cons": "CBSK OHDN RLSG",
}
KNOWN_MAP = {t: s for s, ts in KNOWN.items() for t in ts.split()}
# yangi kompaniyalar uchun: nomidagi so'zlar bo'yicha soha
KEYWORDS = [
    ("bank", r"bank"),
    ("ins", r"sug['ʻ‘’`]?urta|insurance|страх"),
    ("fin", r"lizing|leasing|invest|moliya|mikromoliya|birja|finans|capital"),
    ("energy", r"neft|gaz|ko['ʻ‘’`]?mir|energ|elektr"),
    ("metal", r"metall|kombinat|kon |mining|oltin|mis "),
    ("build", r"sement|cement|qurilish|trest|loyiha|beton|g['ʻ‘’`]isht"),
    ("chem", r"kimyo|azot|dori|farm|pharm|chem"),
    ("trans", r"trans|temiryo|vagon|pochta|logist|avia|port"),
    ("tel", r"telekom|telecom|tech|soft|lab|click|digital|it "),
    ("ind", r"mash|motors|avto|textile|tekstil|zavod|ishlab"),
    ("cons", r"savdo|don|grand|hotel|mehmon|oziq|food|market"),
]


def sector_of(t, name):
    if t in KNOWN_MAP:
        return KNOWN_MAP[t]
    n = (name or "").lower()
    for s, pat in KEYWORDS:
        if re.search(pat, n):
            return s
    return "other"


def get(url, timeout=25, tries=2):
    err = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "uz,ru;q=0.8"})
            with urllib.request.urlopen(req, timeout=timeout, context=_CTX) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            err = e
            time.sleep(2)
    raise err


def clean(s):
    s = htmlmod.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    return re.sub(r"\s+", " ", s).strip()


def num(s):
    s = (s or "").replace("\u00a0", " ").replace(" ", "").replace(",", ".")
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    return float(m.group(0)) if m else None


def parse_listing(page):
    """uzse.uz/isu_infos jadvali: faqat aksiyalar (obligatsiyalar emas)."""
    out = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page, flags=re.S):
        cells = [clean(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, flags=re.S)]
        if len(cells) < 8 or not cells[0].isdigit():
            continue
        name, cat, t, isin, ld = cells[1], cells[2], cells[3], cells[4], cells[5]
        if cat.lower().startswith("bond") or not re.match(r"^[A-Z0-9]{2,8}$", t) or not isin.startswith("UZ7"):
            continue
        name = name.replace("<", "«").replace(">", "»")
        out[t] = {"n": name, "cat": cat, "isin": isin, "ld": ld}
    return out


def parse_ticker(page):
    """Bosh sahifadagi tezkor lenta: ISIN -> (narx, sana)."""
    res = {}
    for block in page.split('class="ticker-item"')[1:]:
        link = re.search(r'isu_cd=(UZ[0-9A-Z]+)', block)
        dm = re.search(r'datetime-value">\s*(\d{2}\.\d{2}\.\d{4})', block)
        cur = re.search(r'price-current.*?price-value">\s*([\d\s\u00a0.,]+)', block, flags=re.S)
        if link and dm and cur:
            p = num(cur.group(1))
            if p:
                res[link.group(1)] = (p, dm.group(1))
    return res


def parse_stock_page(page):
    """Aksiya sahifasidagi "Kunlik narx" jadvalining birinchi (eng yangi) qatori."""
    i = page.find('class="c-date"')
    if i < 0:
        return None
    body = page[i:page.find("</tbody>", i)]
    row = re.search(r"<tr>\s*<td>(\d{2}\.\d{2}\.\d{4})</td>\s*<td[^>]*>(.*?)</td>\s*<td class=\"([^\"]*)\">(.*?)</td>", body, flags=re.S)
    if not row:
        return None
    d, p, cls, ch = row.group(1), num(clean(row.group(2))), row.group(3), num(clean(row.group(4)))
    if not p:
        return None
    if ch is not None and "down" in cls:
        ch = -abs(ch)
    return {"p": p, "d": d, "ch": ch}


def pdate(s):
    try:
        return datetime.strptime(s, "%d.%m.%Y")
    except Exception:
        return datetime(2000, 1, 1)


def fetch_stocks(pages=None):
    """pages: sinov uchun {'listing':..., 'home':..., ISIN: sahifa}."""
    now = datetime.now(TZ)
    stamp = now.strftime("%d.%m.%Y %H:%M")
    reg = {"items": {}, "events": []}
    if os.path.exists(REG):
        try:
            reg = json.load(open(REG, encoding="utf-8"))
        except Exception:
            pass
    items, events, errors = reg.get("items", {}), reg.get("events", []), []
    if not reg.get("events_v2"):  # birinchi ishga tushishdagi noto'g'ri "yangi" yozuvlarni tozalash
        events = []
        reg["events_v2"] = True

    # 1) rasmiy ro'yxat
    try:
        lst = parse_listing(pages["listing"] if pages else get(BASE + "/isu_infos?locale=uz", timeout=40))
        if items and len(lst) < 0.6 * len(items):
            errors.append(f"ro'yxat shubhali: {len(lst)} ta (avval {len(items)}) — o'zgartirilmadi")
        elif lst:
            first_run = not items  # birinchi ishga tushishda hammasini "yangi" demaymiz
            for t, v in lst.items():
                if t not in items:
                    if not first_run:
                        events.append({"d": stamp, "e": "new", "t": t, "n": v["n"]})
                    items[t] = {}
                items[t].update(v)
                items[t]["s"] = sector_of(t, v["n"])
            for t in [t for t in items if t not in lst]:
                events.append({"d": stamp, "e": "removed", "t": t, "n": items[t].get("n", "")})
                del items[t]
            reg["listing_checked"] = stamp
    except Exception as e:
        errors.append(f"ro'yxat: {type(e).__name__}: {e}"[:200])

    by_isin = {v.get("isin"): t for t, v in items.items()}

    # 2a) tezkor lenta
    try:
        for isin, (p, d) in parse_ticker(pages["home"] if pages else get(BASE + "/?locale=uz")).items():
            t = by_isin.get(isin)
            if t and pdate(d) >= pdate(items[t].get("d", "01.01.2000")):
                if items[t].get("d") != d or items[t].get("p") != p:
                    items[t]["ch"] = None if items[t].get("d") == d else items[t].get("ch")
                items[t].update({"p": p, "d": d})
    except Exception as e:
        errors.append(f"lenta: {type(e).__name__}: {e}"[:160])

    # 2b) navbat bilan har bir aksiya sahifasi (banklar va hech tekshirilmaganlar birinchi)
    def chk_dt(t):
        try:
            return datetime.strptime(items[t].get("chk", ""), "%d.%m.%Y %H:%M")
        except Exception:
            return datetime(2000, 1, 1)
    queue = sorted(items, key=lambda t: (bool(items[t].get("chk")), chk_dt(t), items[t].get("s") != "bank"))
    fails = 0
    for t in queue[:PER_RUN if not pages else len(queue)]:
        isin = items[t].get("isin")
        try:
            if pages:
                if isin not in pages:
                    continue
                pg = pages[isin]
            else:
                pg = get(f"{BASE}/isu_infos/STK?isu_cd={isin}&locale=uz", timeout=20, tries=1)
            r = parse_stock_page(pg)
            items[t]["chk"] = stamp
            if r:
                items[t].update(r)
            fails = 0
        except Exception:
            fails += 1
            if fails >= 4:  # birja javob bermayapti — keyingi soatda davom etadi
                errors.append("birja sahifalari javob bermadi, keyingi soatda davom etadi")
                break

    reg["items"], reg["events"] = items, [ev for ev in events if pdate(ev["d"][:10]) > now.replace(tzinfo=None) - timedelta(days=60)]
    reg["updated"] = stamp
    if not pages:
        os.makedirs(os.path.dirname(REG), exist_ok=True)
        with open(REG, "w", encoding="utf-8") as f:
            json.dump(reg, f, ensure_ascii=False, indent=1)

    # 3) sayt uchun ro'yxat: banklar birinchi, keyin sohalar, ichida nom bo'yicha
    out = []
    for t, v in items.items():
        p, ch = v.get("p"), v.get("ch")
        pct = round(ch / (p - ch) * 100, 2) if p and ch is not None and p - ch > 0 else None
        out.append({"t": t, "n": v.get("n", ""), "s": v.get("s", "other"), "cat": v.get("cat", ""),
                    "p": p, "c": pct, "d": v.get("d", ""), "u": f"{BASE}/isu_infos/STK?isu_cd={v.get('isin')}"})
    order = {s: i for i, s in enumerate(SECTORS)}
    skey = lambda n: re.sub(r"^(?:[A-Z]{2,5}\s+)?[«<\"'\s]*", "", n).lower()
    out.sort(key=lambda x: (order.get(x["s"], 99), skey(x["n"])))
    dates = [pdate(x["d"]) for x in out if x["d"]]
    if not out:
        raise ValueError("aksiyalar ro'yxati bo'sh; " + "; ".join(errors))
    return {"date": max(dates).strftime("%d.%m.%Y") if dates else "", "source": "uzse.uz",
            "listing_checked": reg.get("listing_checked", ""), "count": len(out),
            "events": reg["events"][-10:], "items": out}, errors
