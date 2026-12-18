import urllib.request
req = urllib.request.Request("https://www.hwcgarage.com/robots.txt", headers={"User-Agent": "HotWheelsList/1.0 (uso personal)"})
print("ROBOTS-INICIO")
print(urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace"))
print("ROBOTS-FIN")
