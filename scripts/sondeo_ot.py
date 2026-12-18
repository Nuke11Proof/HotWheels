"""Solo lectura: estructura de la página de Orange Track."""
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

def text(fragment):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()

body = html[html.find('class="entry-content'):] or html
pos = 0
for m in re.finditer(r"<(h2|h3|h4)[^>]*>(.*?)</\1>|<table.*?</table>", body, re.S):
    if m.group(1):
        print(f"[{m.group(1)}] {text(m.group(2))[:90]}")
    else:
        table = m.group(0)
        head = [text(c) for c in re.findall(r"<th[^>]*>(.*?)</th>", table, re.S)]
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", table, re.S)[1:]
        first = [text(c)[:40] for c in re.findall(r"<td[^>]*>(.*?)</td>", rows[0], re.S)] if rows else []
        img = re.search(r'<img[^>]+>', table)
        srcs = re.findall(r'(data-orig-file|data-src|src)="([^"]+)"', img.group(0)) if img else []
        print(f"   TABLA cols={head} filas={len(rows)} 1ª={first} img={[(k, v[-70:]) for k, v in srcs][:3]}")
