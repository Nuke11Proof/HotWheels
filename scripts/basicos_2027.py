"""Añade al catálogo los básicos nuevos de 2027 que aparezcan en hwbase.com.

- Datos (nombre, código, número, caja y serie) desde hwbase.com.
- Foto: dirección que unnew usa para sus fotos, deducida del nombre. La app muestra
  «Sin foto» si no existe, así que una dirección equivocada no rompe nada.
- Solo añade; no cambia ni borra nada. Con --dry no escribe.
"""
import json
import re
import sys
import time
import unicodedata
import urllib.request
from html import unescape

BASE = "https://hwbase.com"
FILE = "data/mainline-2027.json"
DRY = "--dry" in sys.argv
UA = {"User-Agent": "HotWheelsList/1.0 (uso personal)"}


def get(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except OSError as error:
            print("reintento", attempt + 1, url[-50:], error)
            time.sleep(8)
    return None


def slug(name):
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    name = re.sub(r"[’'`]", "", name)
    return re.sub(r"[^a-z0-9]+", "-", name).strip("-")


listing = get(BASE + "/mainline/2027/all")
if not listing:
    sys.exit("No se pudo leer hwbase: no se cambia nada.")
items = re.findall(r'"item":"(https://hwbase\.com/model/[^"]+)","name":"([^"]+)"', listing)
print("Modelos en hwbase:", len(items))
if len(items) < 50:
    sys.exit("La lista no tiene la forma esperada: no se cambia nada.")

models = json.load(open(FILE, encoding="utf-8"))
known = {m["sku"].upper() for m in models if m.get("sku")}
added, skipped = [], []
# Misma caja = mismo nombre y orden que ya usa el catálogo (p. ej. «Caja D · adelanto»).
waves = {}
for m in models:
    match = re.match(r"Caja ([A-F])", m.get("wave") or "")
    if match and m.get("waveOrder"):
        waves.setdefault(match.group(1), (m["wave"], m["waveOrder"]))
for url, name in items:
    sku = url.rsplit("-", 1)[-1].upper()
    if sku in known:
        continue
    if len(added) >= 60:
        print("Tope de 60 nuevos por ejecución: el resto, la próxima semana.")
        break
    page = get(url)
    time.sleep(1)
    if not page:
        skipped.append(f"{name} ({sku}): sin respuesta")
        continue
    plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", unescape(re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", page, flags=re.S))))
    found = re.search(r"Toy number (\w+) Collector number (\d+) Series 2027 Mainline · Case ([A-F]) Segment (.+?) \d+/\d+", plain)
    title = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)
    if not found or not title:
        skipped.append(f"{name} ({sku}): página con otra forma")
        continue
    case = found.group(3)
    full_name = unescape(re.sub(r"<[^>]+>", "", title.group(1))).strip()
    model = {"name": full_name, "series": found.group(4).strip(), "sku": found.group(1).upper(), "url": url,
             "number": int(found.group(2))}
    if not re.search(r"\((?:\d+(?:st|nd|rd|th)|\w+) Color", full_name, re.I):
        model["image"] = f"https://www.unnew.co.za/wp-content/uploads/hw2027/hw2027-{slug(full_name)}.jpg"
    wave, order = waves.get(case, (f"Caja {case}", ord(case) - 64))
    model.update(wave=wave, waveOrder=order)
    models.append(model)
    known.add(model["sku"])
    added.append(f"{full_name} · {model['series']} · Caja {case}" + ("" if "image" in model else " · sin foto"))

print(f"Básicos nuevos añadidos: {len(added)}")
for line in added:
    print("  +", line)
for line in skipped:
    print("  ?", line)
if added and not DRY:
    with open(FILE, "w", encoding="utf-8") as file:
        file.write("[\n" + ",\n".join("  " + json.dumps(m, ensure_ascii=False) for m in models) + "\n]\n")
