"""Solo lectura: comprueba si las webs de 2027 se pueden leer y cómo vienen los datos."""
import json, re, urllib.request

PAGES = {
    "unnew": "https://www.unnew.co.za/2027-hot-wheels-models/",
    "orangetrack": "https://orangetrackdiecast.com/2027-hot-wheels-master-list-of-all-lines/",
}
models = json.load(open("data/mainline-2027.json", encoding="utf-8"))
mine = {re.sub(r"[^a-z0-9]", "", m["name"].lower()) for m in models}

for label, url in PAGES.items():
    print("=====", label)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (HotWheelsList uso personal)"})
        html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    except Exception as error:
        print("ERROR", error)
        continue
    print("bytes", len(html))
    imgs = re.findall(r'<img[^>]+>', html)
    print("img tags", len(imgs))
    for tag in imgs[20:23]:
        print("IMG", tag[:300])
    tables = re.findall(r"<table", html)
    print("tablas", len(tables), "| h2", len(re.findall(r"<h2", html)), "| h3", len(re.findall(r"<h3", html)))
    uploads = set(re.findall(r'https://[^"\s]+/wp-content/uploads/hw2027/[^"\s]+', html))
    print("imagenes hw2027:", len(uploads))
    names = [m.group(1) for m in re.finditer(r"<h4[^>]*>(.*?)</h4>", html, re.S)][:5]
    print("h4 ejemplo", names)
    i = html.find("Batmobile")
    print("CONTEXTO", re.sub(r"\s+", " ", html[max(0, i - 400):i + 600]))
