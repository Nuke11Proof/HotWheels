"""Actualiza el catálogo de 2027 desde Orange Track.

- Rellena las fotos que faltan y guarda en el repo las de Orange Track.
- Añade modelos nuevos solo a tablas (series/cajas) que ya existen en el catálogo.
- No borra ni modifica nada de lo que ya hay.
Con --dry no escribe nada, solo informa.
"""
import json
import re
import sys
import time
import urllib.request
from html import unescape
from io import BytesIO
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # sin Pillow se guardan tal cual
    Image = None

URL = "https://orangetrackdiecast.com/2027-hot-wheels-master-list-of-all-lines/"
HOST = "orangetrackdiecast.com"
FILE = "data/mainline-2027.json"
FOLDER = Path("assets/fotos/2027")
DRY = "--dry" in sys.argv
UA = {"User-Agent": "HotWheelsList/1.0 (uso personal)"}


def get(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read(), r.headers.get_content_type()
        except OSError as error:
            print("reintento", attempt + 1, url[-60:], error)
            time.sleep(10)
    return None, None


def shrink(data, kind):
    """Reduce la foto a ~400 px para que pese poco en el móvil."""
    if Image is None or kind == "image/webp":
        return data
    picture = Image.open(BytesIO(data))
    picture.thumbnail((400, 400))
    out = BytesIO()
    if kind == "image/png":
        picture.save(out, "PNG", optimize=True)
    else:
        picture.convert("RGB").save(out, "JPEG", quality=82, optimize=True)
    return out.getvalue()


def text(fragment):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def norm(value):
    return re.sub(r"[^a-z0-9]", "", unescape(value).lower())


def name_key(name, chase=False):
    base = re.sub(r"\(chase\)", "", name, flags=re.I)
    return norm(base) + ("chase" if chase else "")


def sku_of(url):
    match = re.match(r"([a-z]{3}\d{2})_", url.rsplit("/", 1)[-1])
    return match.group(1).upper() if match else None


def small_image(tag):
    """Elige del srcset una versión de ~300-600 px; si no hay, la original."""
    original = (re.search(r'data-orig-file="([^"]+)"', tag) or re.search(r'\bsrc="([^"]+)"', tag)).group(1)
    srcset = re.search(r'srcset="([^"]+)"', tag)
    best = None
    if srcset:
        for part in srcset.group(1).split(","):
            bits = part.strip().split()
            if len(bits) == 2 and bits[1].endswith("w") and 300 <= int(bits[1][:-1]) <= 700:
                if best is None or int(bits[1][:-1]) < best[0]:
                    best = (int(bits[1][:-1]), bits[0])
    return original, (best[1] if best else original)


def parse(html):
    tables, h2, h3 = [], "", ""
    for m in re.finditer(r"<(h2|h3)[^>]*>(.*?)</\1>|<table.*?</table>", html, re.S):
        if m.group(1) == "h2":
            h2, h3 = text(m.group(2)), ""
        elif m.group(1) == "h3":
            h3 = text(m.group(2))
        else:
            head = [text(c) for c in re.findall(r"<th[^>]*>(.*?)</th>", m.group(0), re.S)]
            if "Casting" not in head:
                continue
            rows = []
            for row in re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(0), re.S)[1:]:
                cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
                if len(cells) != len(head):
                    continue
                name = text(cells[head.index("Casting")])
                if not name:
                    continue
                number = text(cells[head.index("#")]) if "#" in head else ""
                chase = "chase" in (number + name).lower()
                img = re.search(r"<img[^>]+>", cells[head.index("Image")]) if "Image" in head else None
                original, small = small_image(img.group(0)) if img else (None, None)
                rows.append({"name": name, "chase": chase, "original": original, "small": small,
                             "sku": sku_of(original) if original else None})
            if rows:
                tables.append({"h2": h2, "h3": h3, "rows": rows})
    return tables


raw, _ = get(URL)
if not raw:
    sys.exit("No se pudo leer Orange Track: no se cambia nada.")
tables = parse(raw.decode("utf-8", "replace"))
total = sum(len(t["rows"]) for t in tables)
print(f"Tablas: {len(tables)} · filas: {total}")
if len(tables) < 20 or total < 100:
    sys.exit("La página no tiene la forma esperada: no se cambia nada.")

models = json.load(open(FILE, encoding="utf-8"))
by_sku = {m["sku"].upper(): m for m in models if m.get("sku")}
by_name = {name_key(m["name"], "(chase)" in m["name"].lower()): m for m in models}

added, filled, unknown = [], [], []
small_by_model = {}
for table in tables:
    matched = []
    for row in table["rows"]:
        model = by_sku.get(row["sku"] or "") or by_name.get(name_key(row["name"], row["chase"]))
        matched.append(model)
        if model and row["small"]:
            small_by_model.setdefault(id(model), row)
    hits = [m for m in matched if m]
    groups = {}
    for m in hits:
        groups[(m["series"], m.get("wave"))] = groups.get((m["series"], m.get("wave")), 0) + 1
    top = max(groups.values()) if groups else 0
    # Tabla conocida: >=60 % de filas coinciden y >=80 % de ellas son de la misma serie y caja.
    if len(hits) < 0.6 * len(table["rows"]) or top < 0.8 * len(hits):
        unknown.append(f"{table['h2']} / {table['h3']} ({len(table['rows'])} modelos)")
        continue
    best = max(groups, key=groups.get)
    template = next(m for m in hits if (m["series"], m.get("wave")) == best)
    for row, model in zip(table["rows"], matched):
        if model and (model["series"], model.get("wave")) != best:
            continue
        if model:
            if not model.get("image") and row["small"]:
                model["image"] = row["small"]
                filled.append(model["name"])
            continue
        new = {k: template[k] for k in ("category", "series", "wave", "waveOrder", "url") if k in template}
        new.update(name=row["name"] + (" (Chase)" if row["chase"] and "chase" not in row["name"].lower() else ""),
                   sku=row["sku"], image=row["small"])
        models.append(new)
        by_name[name_key(new["name"], row["chase"])] = new
        if row["sku"]:
            by_sku[row["sku"]] = new
        small_by_model[id(new)] = row
        added.append(f"{new['name']} ({new['series']})")

# Guarda en el repo las fotos de Orange Track.
saved = failed = 0
for model in models:
    url = model.get("image") or ""
    if HOST not in url:
        continue
    row = small_by_model.get(id(model))
    source = row["small"] if row and row["small"] else url
    if DRY:
        saved += 1
        continue
    data, kind = get(source)
    extension = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}.get(kind)
    if not data or not extension:
        failed += 1
        continue
    FOLDER.mkdir(parents=True, exist_ok=True)
    path = FOLDER / f"{(model.get('sku') or name_key(model['name'])).lower()}.{extension}"
    path.write_bytes(shrink(data, kind))
    model["image"] = path.as_posix()
    saved += 1
    time.sleep(0.2)

print(f"Modelos nuevos añadidos: {len(added)}")
for line in added:
    print("  +", line)
print(f"Fotos rellenadas: {len(filled)}")
for line in filled:
    print("  *", line)
print(f"Fotos {'por guardar' if DRY else 'guardadas'}: {saved} · fallidas: {failed}")
print("Líneas de la web que no están en el catálogo (no se añaden):")
for line in unknown:
    print("  -", line)

if not DRY:
    with open(FILE, "w", encoding="utf-8") as file:
        file.write("[\n" + ",\n".join("  " + json.dumps(m, ensure_ascii=False) for m in models) + "\n]\n")
