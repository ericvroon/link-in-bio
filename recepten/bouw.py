"""Bouwt de productblokken voor de receptpagina's. Gebruik: python3 recepten/bouw.py

Leest op mezzogiorno.org welke producten te bestellen zijn en wat ze kosten.
Is een pagina onleesbaar, dan stopt het script en blijven de blokken zoals ze waren.
"""
import html
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

MAP = os.path.dirname(os.path.abspath(__file__))
SITE = "https://mezzogiorno.org"
AANTAL = 4
TEKST = {
    "nl": {"titel": "Bestel de ingrediënten", "extra": "Ook lekker", "ipv": "In plaats van {}", "knop": "Bestel mee",
           "intro": "Rechtstreeks van de boer, zonder tussenhandel. We kopen samen in, met een hele pallet tegelijk. Levering duurt dus even.",
           "leeg": "De ingrediënten zijn nu even niet te bestellen.", "alles": "Bekijk alle producten", "pad": "/nl/producten/"},
    "en": {"titel": "Order the ingredients", "extra": "Also good", "ipv": "Instead of {}", "knop": "Join the order",
           "intro": "Straight from the farmer, with no middlemen. We buy together, a whole pallet at a time, so delivery takes a while.",
           "leeg": "The ingredients cannot be ordered right now.", "alles": "See all products", "pad": "/en/products/"},
}


def haal(url):
    for poging in range(3):
        try:
            verzoek = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; receptblok)"})
            with urllib.request.urlopen(verzoek, timeout=30) as r:
                return r.read().decode("utf-8")
        except OSError as fout:
            if poging == 2:
                raise ValueError(f"{url}: {fout}")
            time.sleep(3)


def zoek(patroon, tekst, url, wat):
    m = re.search(patroon, tekst, re.S)
    if not m:
        raise ValueError(f"{url}: {wat} niet gevonden")
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).split())


def lees(url):
    """Leest naam, prijs, inhoud, foto en beschikbaarheid van een productpagina."""
    bron = haal(url)
    blok = zoek_blok(bron, url)
    te_koop, uit = "data-add-to-cart" in blok, re.search(r"<a[^>]*\sdisabled[\s>]", blok)
    if te_koop == bool(uit):
        raise ValueError(f"{url}: beschikbaarheid onduidelijk")
    inhoud = re.search(r'</h5><span class="color-green[^>]*>(.*?)</span>', blok)
    return {
        "url": url,
        "bron": bron,
        "te_koop": te_koop,
        "naam": zoek(r'<h2 class="margin-t-0">(.*?)</h2>', blok, url, "naam"),
        "prijs": zoek(r'<h2 class="[^"]*\bprice\b[^"]*">(.*?)</h2>', blok, url, "prijs"),
        "inhoud": html.unescape(inhoud.group(1)).strip() if inhoud else "",
        "foto": zoek(r'data-src="(/images/products/[^"?]+)', blok, url, "foto"),
    }


def zoek_blok(bron, url):
    begin, eind = bron.find('<div class="product-detail'), bron.find("/tab:about/")
    if begin < 0 or eind < begin:
        raise ValueError(f"{url}: productgegevens niet gevonden")
    return bron[begin:eind]


def product(slug):
    nl = lees(f"{SITE}/nl/product/{slug}/")
    en_url = re.search(r'<link rel="alternate" href="([^"]+)" hreflang="en">', nl["bron"])
    if not en_url or not en_url.group(1).startswith(f"{SITE}/en/product/"):
        raise ValueError(f"{nl['url']}: Engelse pagina niet gevonden")
    return {"nl": nl, "en": lees(html.unescape(en_url.group(1)))}


def kies(recept, producten, taal):
    """Per ingredient het eerste dat te bestellen is, daarna aanvullen tot vier."""
    gekozen, w = {}, TEKST[taal]
    for vak in recept["vakken"]:
        for slug in vak["producten"]:
            if slug not in gekozen and producten[slug][taal]["te_koop"]:
                eerste = vak["producten"][0]
                gekozen[slug] = vak["soort"][taal] if slug == eerste else w["ipv"].format(producten[eerste][taal]["naam"].lower())
                break
    for slug in recept["extra"]:
        if len(gekozen) < AANTAL and slug not in gekozen and producten[slug][taal]["te_koop"]:
            gekozen[slug] = w["extra"]
    return list(gekozen.items())[:AANTAL]


def pagina(recept, producten, taal):
    e, w = html.escape, TEKST[taal]
    tegels = ""
    for slug, soort in kies(recept, producten, taal):
        p = producten[slug][taal]
        foto = f"{SITE}{p['foto']}?resolution=418x474&quality=90&type=webp&background=FFFFFFFF"
        sub = " · ".join(x for x in (p["inhoud"], p["prijs"]) if x)
        tegels += (f'<a href="{e(p["url"])}" target="_top"><img src="{e(foto)}" alt="" width="418" height="474">'
                   f'<span class="soort">{e(soort)}</span><strong>{e(p["naam"])}</strong>'
                   f'<span class="prijs">{e(sub)}</span><span class="knop">{w["knop"]}</span></a>\n')
    if tegels:
        inhoud = f'<p>{w["intro"]}</p>\n<div class="rij">\n{tegels}</div>'
    else:
        inhoud = f'<p>{w["leeg"]}</p>\n<a class="knop alles" href="{SITE}{w["pad"]}" target="_top">{w["alles"]}</a>'
    return f'''<!doctype html>
<html lang="{taal}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<meta name="referrer" content="no-referrer">
<title>{w["titel"]}</title>
<link rel="stylesheet" href="../../stijl.css">
</head>
<body>
<h2>{w["titel"]}</h2>
{inhoud}
</body>
</html>
'''


def main():
    with open(os.path.join(MAP, "recepten.json"), encoding="utf-8") as f:
        recepten = json.load(f)
    slugs = sorted({s for r in recepten.values() for s in r["extra"] + [p for v in r["vakken"] for p in v["producten"]]})
    try:
        with ThreadPoolExecutor(4) as ex:
            producten = dict(zip(slugs, ex.map(product, slugs)))
    except ValueError as fout:
        sys.exit(f"Niets aangepast. {fout}")
    for naam, recept in recepten.items():
        for taal in TEKST:
            doel = os.path.join(MAP, taal, naam)
            os.makedirs(doel, exist_ok=True)
            with open(os.path.join(doel, "index.html"), "w", encoding="utf-8") as f:
                f.write(pagina(recept, producten, taal))
        print(naam, [s for s, _ in kies(recept, producten, "nl")])


if __name__ == "__main__":
    main()
