"""Solo lectura: muestra cómo viene un modelo en la web de unnew."""
import re, urllib.request

req = urllib.request.Request("https://www.unnew.co.za/2027-hot-wheels-models/",
                             headers={"User-Agent": "Mozilla/5.0 (HotWheelsList uso personal)"})
html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
for needle in ("hw2027-batmobile", "JNX81"):
    i = html.find(needle)
    print("=====", needle, i)
    print(re.sub(r"\s+", " ", html[max(0, i - 1500):i + 1500]))
j = html.find("<table")
print("===== TABLA", re.sub(r"\s+", " ", html[j:j + 1200]))
