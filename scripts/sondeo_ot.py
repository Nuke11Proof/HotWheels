import re, time, urllib.request
from html import unescape
def get(url, head=False):
    for a in range(2):
        try:
            req = urllib.request.Request(url, method="HEAD" if head else "GET", headers={"User-Agent": "HotWheelsList/1.0 (uso personal)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.headers.get_content_type(), (b"" if head else r.read().decode("utf-8", "replace"))
        except Exception as e:
            err = str(e)[:80]; time.sleep(3)
    return err, None, ""
for u in ["https://www.unnew.co.za/wp-content/uploads/hw2027/hw2027-batmobile.jpg",
          "https://www.unnew.co.za/wp-content/uploads/hw2027/hw2027-no-existe-xyz.jpg"]:
    print("HEAD", u[-40:], get(u, True)[:2])
st, _, html = get("https://hwbase.com/model/batmobile-jnx81")
print("MODELO", st, len(html))
txt = re.sub(r"\s+", " ", unescape(re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S)))
txt = re.sub(r"<[^>]+>", " ", txt); txt = re.sub(r"\s+", " ", txt)
i = txt.find("Batmobile")
print("TEXTO", txt[i:i+900])
print("LDJSON", [x[:500] for x in re.findall(r'application/ld\+json">(.*?)</script>', html, re.S) if "Product" in x or "Vehicle" in x][:2])
st, _, lista = get("https://hwbase.com/mainline/2027/c")
print("CAJA-C", st, len(re.findall(r'href="/model/', lista)))
