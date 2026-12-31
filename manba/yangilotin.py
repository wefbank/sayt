import re
KEEP = ["THE HISOBCHI", "World Economy & Finance Bank", "WEFB", "Gulzodabonu J. Ibroximova", "info@wefb.uz", "cbu.uz", "uzse.uz", "wefb.uz"]
AP = "['ʻ‘`’]"
def conv(s):
    if not isinstance(s, str): return s
    keep = {}
    for i, k in enumerate(KEEP):
        if k in s:
            ph = f"\uE000{i}\uE001"; keep[ph] = k; s = s.replace(k, ph)
    s = re.sub(r"([sS])" + AP + r"([hH])", lambda m: m.group(1)+"\uE002"+m.group(2), s)   # Is'hoq -> Ishoq
    s = re.sub(r"O" + AP, "Ö", s); s = re.sub(r"o" + AP, "ö", s)
    s = re.sub(r"G" + AP, "Ğ", s); s = re.sub(r"g" + AP, "ğ", s)
    s = re.sub(r"SH", "Ş", s); s = re.sub(r"Sh", "Ş", s); s = s.replace("sh", "ş")
    s = re.sub(r"CH", "Ç", s); s = re.sub(r"Ch", "Ç", s); s = s.replace("ch", "ç")
    s = s.replace("\uE002", "")
    for ph, k in keep.items(): s = s.replace(ph, k)
    return s
def deep(v):
    if isinstance(v, str): return conv(v)
    if isinstance(v, list): return [deep(x) for x in v]
    if isinstance(v, tuple): return tuple(deep(x) for x in v)
    if isinstance(v, dict): return {k: deep(x) for k, x in v.items()}
    return v
