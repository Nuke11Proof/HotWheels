"""Prueba de solo lectura: cuántas fotos de 2026 se pueden sacar de Hot Wheels Wiki."""
import json
import re
import urllib.request
from html import unescape

API = ("https://hotwheels.fandom.com/api.php?action=parse&prop=text&format=json"
       "&formatversion=2&page=List_of_2026_Hot_Wheels")

request = urllib.request.Request(API, headers={"User-Agent": "HotWheelsList/1.0 (uso personal)"})
with urllib.request.urlopen(request, timeout=60) as response:
    html = json.load(response)["parse"]["text"]

with open("data/mainline-2026.json", encoding="utf-8") as file:
    models = json.load(file)

def key(text):
    return re.sub(r"[^a-z0-9]", "", unescape(text).lower())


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

found = [m for m in models if key(m["name"]) in photos]

print(f"Modelos 2026: {len(models)}")
print(f"Filas en la wiki: {len(rows)}")
print(f"Con foto encontrada por nombre: {len(found)}")
for model in found[:5]:
    print(model["number"], model["name"], photos[key(model["name"])])
