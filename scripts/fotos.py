"""Guarda las fotos de un año de Hot Wheels Wiki en el repo y las enlaza al catálogo."""
import json
import re
import sys
import time
from pathlib import Path
import urllib.request
from html import unescape

YEAR = sys.argv[1]
API = ("https://hotwheels.fandom.com/api.php?action=parse&prop=text&format=json"
       f"&formatversion=2&page=List_of_{YEAR}_Hot_Wheels")

request = urllib.request.Request(API, headers={"User-Agent": "HotWheelsList/1.0 (uso personal)"})
with urllib.request.urlopen(request, timeout=60) as response:
    html = json.load(response)["parse"]["text"]

with open(f"data/mainline-{YEAR}.json", encoding="utf-8") as file:
    models = json.load(file)

def key(text):
    return re.sub(r"[^a-z0-9]", "", unescape(text).lower())


# Modelos que en la wiki se llaman de otra forma.
ALIASES = {
    "Chevy Blazer 4x4": "Chevy Blazer 4×4",
    "Batmobile (The Batman)": "Batmobile",
    "'20 Ford Mustang Shelby GT500": "2020 Ford Mustang Shelby GT500",
    "'18 Honda Civic Type R": "2018 Honda Civic Type R",
    "HW Braille Racer - Twin Mill": "Braille Racer - Twin Mill",
    "Mazda RX-3 (Tooned)": "Mazda RX-3",
    "Subaru Impreza": "Subaru Impreza WRX",
    "'70 Dodge Charger (Tooned)": "'70 Dodge Charger",
}

rows = re.findall(r"<tr[^>]*>.*?</tr>", html, re.S)
photos = {}
for row in rows:
    image = re.search(r'(?:data-src|src)="(https://static\.wikia[^"]+)"', row)
    if not image or "Not_Available" in image.group(1):
        continue
    for cell in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S):
        name = key(re.sub(r"<[^>]+>", "", cell))
        if name:
            photos.setdefault(name, image.group(1))

folder = Path(f"assets/fotos/{YEAR}")
folder.mkdir(parents=True, exist_ok=True)
saved, failed, missing = 0, [], []

for model in models:
    if model.get("image"):
        continue  # no se pisan las fotos que ya había
    url = photos.get(key(model["name"])) or photos.get(key(ALIASES.get(model["name"], "")))
    if not url:
        missing.append(model["name"])
        continue
    url = re.sub(r"/scale-to-width-down/\d+", "/scale-to-width-down/300", url)
    try:
        download = urllib.request.Request(url, headers={"User-Agent": "HotWheelsList/1.0 (uso personal)"})
        with urllib.request.urlopen(download, timeout=60) as response:
            data = response.read()
            kind = response.headers.get_content_type()
        extension = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}[kind]
    except (OSError, KeyError) as error:
        failed.append(f"{model['name']}: {error}")
        continue
    path = folder / f"{key(model['name'])}.{extension}"
    path.write_bytes(data)
    model["image"] = path.as_posix()
    saved += 1
    time.sleep(0.2)

with open(f"data/mainline-{YEAR}.json", "w", encoding="utf-8") as file:
    lines = ("  " + json.dumps(m, ensure_ascii=False) for m in models)
    file.write("[\n" + ",\n".join(lines) + "\n]\n")

print(f"Fotos guardadas: {saved}")
print("Sin foto en la wiki:", ", ".join(missing))
print("Descargas fallidas:", "; ".join(failed))
