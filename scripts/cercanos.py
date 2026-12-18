"""Solo lectura: para los modelos sin foto, muestra nombres parecidos en la wiki."""
import json, re, urllib.request
from html import unescape

def key(t):
    return re.sub(r"[^a-z0-9]", "", unescape(t).lower())

for year in ("2025", "2026"):
    api = ("https://hotwheels.fandom.com/api.php?action=parse&prop=text&format=json"
           f"&formatversion=2&page=List_of_{year}_Hot_Wheels")
    req = urllib.request.Request(api, headers={"User-Agent": "HotWheelsList/1.0 (uso personal)"})
    html = json.load(urllib.request.urlopen(req, timeout=60))["parse"]["text"]
    names = {}
    for row in re.findall(r"<tr[^>]*>.*?</tr>", html, re.S):
        has_photo = bool(re.search(r'(?:data-src|src)="https://static\.wikia', row)) and "Not_Available" not in row
        for cell in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S):
            text = unescape(re.sub(r"<[^>]+>", "", cell)).strip()
            if text and len(text) > 3:
                names[key(text)] = (text, has_photo)
    models = json.load(open(f"data/mainline-{year}.json", encoding="utf-8"))
    for m in models:
        if m.get("image"):
            continue
        base = key(re.sub(r"\(.*?\)", "", m["name"]))
        near = [f"{v[0]}{'' if v[1] else ' (sin foto)'}" for k, v in names.items()
                if len(base) > 4 and (base[:7] in k or k[:7] in base)][:5]
        print(year, m["number"], m["name"], "->", near)
