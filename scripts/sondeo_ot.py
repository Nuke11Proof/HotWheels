"""Solo lectura: ¿se pueden leer las webs de los básicos de 2027 desde Actions?"""
import re, sys, time, urllib.request
from html import unescape

PAGES = [
    "https://allhotwheels.com/",
    "https://allhotwheels.com/car/2027/mainline/jny02/84-audi-sport-quattro",
    "https://allhotwheels.com/cars/2027/mainline",
    "https://hwbase.com/",
    "https://hwbase.com/model/84-audi-sport-quattro-2nd-color-jpd60",
    "https://www.hwcgarage.com/",
]
for url in PAGES:
    print("=====", url)
    html = None
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "HotWheelsList/1.0 (uso personal)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                html = r.read().decode("utf-8", "replace")
                print("status", r.status, "bytes", len(html))
            break
        except Exception as error:
            print("ERROR", str(error)[:120])
            time.sleep(5)
    if not html:
        continue
    title = re.search(r"<title>(.*?)</title>", html, re.S)
    print("title", unescape(title.group(1)).strip()[:100] if title else "-")
    if "One moment" in html or "Just a moment" in html or "captcha" in html.lower():
        print("POSIBLE BLOQUEO ANTI-BOT")
    links = sorted(set(re.findall(r'href="([^"]*2027[^"]*)"', html)))
    print("enlaces con 2027:", len(links), links[:8])
    print("imagenes:", len(re.findall(r"<img", html)))
