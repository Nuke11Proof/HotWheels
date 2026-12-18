"""Solo lectura: títulos, anclas y tablas de Orange Track, en orden."""
import re, time, urllib.request
from html import unescape

URL = "https://orangetrackdiecast.com/2027-hot-wheels-master-list-of-all-lines/"
for attempt in range(4):
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "HotWheelsList/1.0 (uso personal)"})
        html = urllib.request.urlopen(req, timeout=90).read().decode("utf-8", "replace")
        break
    except Exception as error:
        print("reintento", attempt, error)
        time.sleep(10)
else:
    raise SystemExit("sin respuesta")

def text(f):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", f))).strip()

start = html.find("MASTER LIST of all lines")
end = html.find("2026 Hot Wheels MASTER LIST", start + 10)
print("rango", start, end)
body = html[start:html.find("Extensions", end) + 60000] if end > 0 else html[start:]
pat = r'<(h[1-6])([^>]*)>(.*?)</\1>|<table.*?</table>|<(p|div)[^>]*\bid="([^"]+)"[^>]*>|<a[^>]*\bid="([^"]+)"|<p[^>]*>\s*<strong>([^<]{3,60})</strong>\s*</p>'
for m in re.finditer(pat, body, re.S):
    if m.group(1):
        ident = re.search(r'id="([^"]+)"', m.group(2))
        print(f"[{m.group(1)}] id={ident.group(1) if ident else '-'} :: {text(m.group(3))[:80]}")
    elif m.group(0).startswith("<table"):
        t = m.group(0)
        head = [text(c) for c in re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)]
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S)[1:]
        imgs = re.findall(r'data-orig-file="[^"]*/([^"/]+)"', t)
        print(f"   TABLA {head} filas={len(rows)} img0={imgs[0][:60] if imgs else '-'}")
    elif m.group(5) or m.group(6):
        print(f"   ancla id={m.group(5) or m.group(6)}")
    elif m.group(7):
        print(f"   <strong> {m.group(7)}")
