"""Solo lectura: estructura de la lista de básicos 2027 en hwbase.com."""
import re, time, urllib.request
from html import unescape

def get(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "HotWheelsList/1.0 (uso personal)"})
            return urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
        except Exception as error:
            print("ERROR", url, str(error)[:100]); time.sleep(5)

html = get("https://hwbase.com/mainline/2027/all")
print("bytes", len(html or ""))
models = sorted(set(re.findall(r'href="(/model/[^"]+)"', html)))
print("enlaces /model/:", len(models), models[:3])
i = html.find("/model/")
print("CONTEXTO", re.sub(r"\s+", " ", html[max(0, i - 800):i + 1200]))
print("img", [t[:200] for t in re.findall(r"<img[^>]+>", html)][:4])
print("robots", (get("https://hwbase.com/robots.txt") or "")[:400].replace("\n", " | "))
m = get("https://hwbase.com" + models[0]) if models else None
if m:
    print("MODELO og:image", re.findall(r'property="og:image" content="([^"]+)"', m))
    print("MODELO imgs", [t[:200] for t in re.findall(r"<img[^>]+>", m)][:4])
    t = re.search(r"<h1[^>]*>(.*?)</h1>", m, re.S)
    print("MODELO h1", re.sub(r"<[^>]+>", " ", t.group(1)).strip() if t else None)
