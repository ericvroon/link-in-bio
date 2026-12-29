"""Maakt nl/index.html en en/index.html uit posts.json. Gebruik: python3 bouw.py"""
import html
import json
import os

MAP = os.path.dirname(os.path.abspath(__file__))
SITE = "https://mezzogiorno.org"
MAANDEN = {
    "nl": "januari februari maart april mei juni juli augustus september oktober november december".split(),
    "en": "January February March April May June July August September October November December".split(),
}
TEKST = {
    "nl": {"titel": "De laatste posts van Mezzogiorno", "nieuw": "Onze laatste post", "eerder": "Eerder op Instagram",
           "meer": "Meer om te bekijken", "best": "Producten uit onze posts", "boer": "Boer"},
    "en": {"titel": "The latest posts from Mezzogiorno", "nieuw": "Our latest post", "eerder": "Earlier on Instagram",
           "meer": "More to explore", "best": "Products in our posts", "boer": "Farmer"},
}


def e(tekst):
    return html.escape(tekst, quote=True)


def foto(pad):
    return f"../{e(pad)}" if pad.startswith("fotos/") else f"{SITE}{e(pad)}?type=webp&amp;quality=85&amp;resolution=900x0"


def datum(d, taal):
    jaar, maand, dag = d.split("-")
    return f"{int(dag)} {MAANDEN[taal][int(maand) - 1]}"


def tegel(x, taal, soort=""):
    label = f'<span class="soort">{e(soort)}</span>' if soort else ""
    t = x[taal]
    return (f'<a href="{SITE}{e(t["link"])}" target="_top"><img src="{foto(x["foto"])}" alt="">'
            f'{label}<strong>{e(t["titel"])}</strong>{e(t.get("sub", ""))}</a>\n')


with open(os.path.join(MAP, "posts.json"), encoding="utf-8") as f:
    data = json.load(f)
posts = sorted(data["posts"], key=lambda p: p["datum"], reverse=True)
for taal, w in TEKST.items():
    p = posts[0]
    t = p[taal]
    uit = f'''<!doctype html>
<html lang="{taal}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{w["titel"]}</title>
<link rel="stylesheet" href="../stijl.css">
</head>
<body>
<section>
<h2>{w["nieuw"]}</h2>
<a class="nieuwste" href="{SITE}{e(t["link"])}" target="_top"><img src="{foto(p["foto"])}" alt=""><div><span class="soort">{datum(p["datum"], taal)}</span><strong>{e(t["titel"])}</strong>{e(t["tekst"])}<span class="knop">{e(t["knop"])}</span></div></a>
</section>
'''
    eerder = [tegel(x, taal, datum(x["datum"], taal)) for x in posts[1:5]]
    kop = w["eerder"] if len(eerder) == 4 else w["meer"]
    gebruikt = {x[taal]["link"] for x in posts[:5]}
    boeren = [b for b in data["boeren"] if b[taal]["link"] not in gebruikt]
    eerder += [tegel(b, taal, w["boer"]) for b in boeren[:4 - len(eerder)]]
    uit += f'<section>\n<h2>{kop}</h2>\n<div class="rij">\n{"".join(eerder)}</div>\n</section>\n'
    uit += f'<section>\n<h2>{w["best"]}</h2>\n<div class="rij">\n{"".join(tegel(x, taal) for x in data["producten"][:4])}</div>\n</section>\n</body>\n</html>\n'
    with open(os.path.join(MAP, taal, "index.html"), "w", encoding="utf-8") as f:
        f.write(uit)
