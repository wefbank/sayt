#!/usr/bin/env python3
"""Tijorat banklarining naqd valyuta ayirboshlash kurslari.

Har bir kurs faqat bankning o'z rasmiy saytidan olinadi. Har bir qiymat
Markaziy bank kursi bilan solishtirib tekshiriladi (nazoratchi): mantiqqa
to'g'ri kelmagan qiymat saytga chiqmaydi.
"""
import html as htmlmod
import json
import re
import ssl
import urllib.request
from datetime import datetime, timedelta, timezone

TZ = timezone(timedelta(hours=5))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
CCYS = ["USD", "EUR", "RUB", "GBP", "CHF", "JPY", "CNY", "KZT"]
_CTX = ssl.create_default_context()
_CTX.check_hostname = False
_CTX.verify_mode = ssl.CERT_NONE


def get(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "uz,ru;q=0.8,en;q=0.5",
                                               "Accept": "text/html,application/json,*/*"})
    with urllib.request.urlopen(req, timeout=timeout, context=_CTX) as r:
        return r.read().decode("utf-8", "replace")


def text(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S | re.I)
    s = htmlmod.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s)


def fnum(s):
    if s is None:
        return None
    s = s.replace("\u00a0", " ").replace("*", "").strip()
    if not s or s == "-":
        return None
    s = s.replace(" ", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


N = r"(\d+(?:[.,]\d+)?)"                                    # 12250  yoki 12253.71
NS = r"(\d{4,}(?:[.,]\d+)?|\d{1,3}(?: \d{3})+(?:[.,]\d+)?|\d{1,3}(?:[.,]\d+)?)"  # 12 303,85
CC = "(" + "|".join(CCYS) + ")"


def seg(t, start, end=None, length=1500):
    i = t.find(start)
    if i < 0:
        return ""
    i += len(start)
    j = t.find(end, i) if end else -1
    return t[i:j] if j > 0 else t[i:i + length]


def triples(s, pat):
    out = {}
    for m in re.finditer(pat, s):
        c = m.group(1)
        if c not in out:
            out[c] = [fnum(m.group(2)), fnum(m.group(3))]
    return out


# --- har bir bank uchun o'qish qoidasi -------------------------------------------

def p_nbu(s):
    out = {}
    for c, b, se in re.findall(r'<option value="([A-Z]{3})" data-buy="([^"]*)" data-sell="([^"]*)"', s):
        if c in CCYS and c not in out:
            out[c] = [fnum(b), fnum(se)]
    return out


def p_octo(s):
    m = re.search(r"data-rates='(\{.*?\})'", s, flags=re.S)
    d = json.loads(m.group(1))
    return {c: [v.get("buy"), v.get("sell")] for c, v in d.items() if c in CCYS}


def p_ipak(s):
    out = {}
    for c, b, se in re.findall(r'"(' + "|".join(CCYS) + r')","[^"]*",\{"buy":\d+,"sell":\d+,"cb":\d+\},(\d+),(\d+),\d+', s):
        if c not in out:
            out[c] = [int(b) / 100, int(se) / 100]
    return out


def p_infin(s):
    t = text(s)
    i = t.find("Valyuta USD")
    if i < 0:
        return {}
    head = t[i + 8:t.find("MB kurs", i)].split()
    sp = seg(t[i:], "Ayrboshlash shoxobchasi Olish", "Ilova")
    parts = sp.split("Sotish")
    if len(parts) < 2:
        return {}
    tok = lambda x: re.findall(r"\d{1,3}(?: \d{3})*\.\d+|-", x)
    buys, sells = tok(parts[0]), tok(parts[1])
    return {c: [fnum(buys[k]) if k < len(buys) else None, fnum(sells[k]) if k < len(sells) else None]
            for k, c in enumerate(head) if c in CCYS}


def p_davr(s):
    t = seg(text(s), "Bank ofislarida valyutalar kursi", "Yuridik")
    out = {}
    for c, cb, sell, buy in re.findall(CC + r" " + NS + r" " + NS + r" " + NS, t):
        out.setdefault(c, [fnum(buy), fnum(sell)])
    return out


def p_aab(s):
    return triples(seg(text(s), "MB kursi", "Valyuta Sotib"), CC + r" = " + N + r" " + N)


def p_aloqa(s):
    return triples(seg(text(s), "MB kursi", "MB kursi"), CC + r"\*? [^\d]{0,40}?" + N + r"\*? " + N)


def p_mk(s):
    return triples(seg(text(s), "MB ", "Kurs "), CC + r" " + N + r" " + N + r" " + N)


def p_ofb(s):
    return triples(seg(text(s), "Valyuta Sotib olish Sotish", "Boshqa valyutalar"), CC + r" [^\d]{0,40}?" + N + r" " + N)


def p_trust(s):
    return triples(seg(text(s), "Valyuta Sotib olish Sotish MB kursi", "Sot", 600), CC + r" " + N + r" " + N + r" " + N)


BANKS = [
    ("Milliy bank", "https://nbu.uz/jismoniy-shaxslar-valyutalar-kursi", p_nbu),
    ("Asia Alliance Bank", "https://aab.uz/uz/", p_aab),
    ("Aloqabank", "https://aloqabank.uz/uz/", p_aloqa),
    ("Davr Bank", "https://abbdavr-bank.uz/uz/exchange-rate", p_davr),
    ("InFinBank", "https://www.infinbank.com/uz/private/exchange-rates/", p_infin),
    ("Ipak Yo'li banki", "https://ipakyulibank.uz/physical/valyuta-ayirboshlash", p_ipak),
    ("Mikrokreditbank", "https://mkbank.uz/uz/", p_mk),
    ("Octobank", "https://octobank.uz/", p_octo),
    ("Orient Finans Bank", "https://ofb.uz/", p_ofb),
    ("Trastbank", "https://trustbank.uz/uz/services/exchange-rates/", p_trust),
]


def check(rates, cb):
    """Nazoratchi: har bir kursni Markaziy bank kursi bilan solishtiradi."""
    ok = {}
    for c, v in rates.items():
        if c not in cb or not v or len(v) < 2:
            continue
        b, s = v
        r = cb[c]
        if not b or not s or b > s:
            continue
        if not (0.5 * r <= b <= 1.03 * r and 0.97 * r <= s <= 1.6 * r):
            continue
        ok[c] = [round(b, 2), round(s, 2)]
    return ok


def fetch_banks(cb_rates, pages=None):
    """cb_rates: {'USD': 12303.85, ...} (1 birlik uchun). pages: sinov uchun tayyor sahifalar."""
    now = datetime.now(TZ).strftime("%d.%m.%Y %H:%M")
    items, errors = [], {}
    for name, url, fn in BANKS:
        try:
            s = pages[name] if pages else get(url)
            r = check(fn(s), cb_rates)
            if r:
                items.append({"n": name, "u": url, "t": now, "r": r})
            else:
                errors[name] = "kurs topilmadi yoki tekshiruvdan o'tmadi"
        except Exception as e:
            errors[name] = f"{type(e).__name__}: {e}"[:160]
    return {"date": now[:10], "source": "banklarning rasmiy saytlari", "items": items, "errors": errors}
