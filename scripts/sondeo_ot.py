"""Solo lectura: estructura de la lista de 2027 en hwcgarage.com."""
import re, time, urllib.request

def get(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "HotWheelsList/1.0 (uso personal)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as error:
            print("ERROR", url, str(error)[:100]); time.sleep(5)

html = get("https://www.hwcgarage.com/annee/2027") or ""
print("bytes", len(html))
links = sorted(set(re.findall(r'href="(/vehicule/[^"]+)"', html)))
print("vehiculos:", len(links), links[:5])
print("paginas:", sorted(set(re.findall(r'href="([^"]*(?:page|p)=\d+[^"]*)"', html)))[:6])
i = html.find("/vehicule/")
print("CONTEXTO", re.sub(r"\s+", " ", html[max(0, i - 700):i + 900]))
print("imgs", [t[:240] for t in re.findall(r"<img[^>]+>", html)][8:12])
print("robots", (get("https://www.hwcgarage.com/robots.txt") or "")[:300].replace("\n", " | "))
