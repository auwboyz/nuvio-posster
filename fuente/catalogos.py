#!/usr/bin/env python3
"""Crea los dos archivos que se importan:
  1-aiometadata-catalogos.json  (AIOMetadata: Catalogs > Import Setup)
  2-nuvio-carpetas.json         (Nuvio: Collections > Import)"""
import json, os, sys
BASE = "https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/"
HOY = "__tmdb_date__:today:to"
K = {12339: "slasher", 233450: "proto-slasher", 6152: "supernatural", 256183: "supernatural horror", 185408: "supernatural horror", 9853: "paranormal", 12377: "zombie", 186565: "zombie apocalypse", 10327: "undead",
     3133: "vampire", 9259: "vampire hunter", 174878: "female vampire", 166720: "vampire slayer", 3358: "haunted house", 10224: "haunting", 162846: "ghost", 230191: "haunted", 3350: "poltergeist",
     161261: "demonic possession", 2626: "exorcism", 9712: "possession", 159940: "exorcist", 10114: "evil spirit", 616: "witch", 40931: "witchcraft", 162806: "coven", 177894: "witch hunt", 177901: "evil witch",
     12564: "werewolf", 180084: "werewolf child", 1299: "monster", 13031: "creature", 158126: "creature feature", 11100: "giant monster", 33696: "sea monster", 223059: "animal horror",
     295907: "psychological horror", 157902: "psychological", 12565: "psychological thriller", 163053: "found footage", 209568: "folk horror", 11083: "paganism", 162745: "ritual sacrifice",
     9951: "alien", 9882: "space", 14909: "alien invasion", 191586: "trapped in space", 15250: "alien infection", 4862: "alien life-form", 315058: "horror", 250593: "horror anthology", 8087: "horror"}
G = {27: "Horror", 10765: "Sci-Fi & Fantasy", 9648: "Mystery", 18: "Drama", 10762: "Kids", 10751: "Family"}
TV = [315058, 256183, 295907, 250593, 8087]          # TMDB no tiene género "terror" para series: se usan palabras clave
cats, cols = [], []

def cat(slug, tipo, nombre, kw=None, y=False, pais=None, prov=None, dias=None, votos=0, generos_tv=False):
    peli = tipo == "movie"; f = "primary_release_date" if peli else "first_air_date"; j = "and" if y else "or"
    ps = {"include_adult": False, "sort_by": f+".desc", f+".lte": f"__tmdb_date__:last_{dias}_days:to" if dias else HOY}
    fs = {"catalogName": nombre, "discoverSource": "tmdb", "catalogType": tipo, "sortBy": f+".desc", "cacheTTL": 43200, "includeAdult": False, "releasedOnly": False,
          ("movieDatePreset" if peli else "seriesDatePreset"): f"last_{dias}_days" if dias else "custom"}
    if dias: ps[f+".gte"] = f"__tmdb_date__:last_{dias}_days:from"
    if peli: ps["with_genres"] = "27"; fs.update(includeGenres=[{"id": 27, "label": G[27]}], genreJoinMode="or")
    else:
        kw = kw or TV
        ps["without_genres"] = "10762,10751"; fs.update(excludeGenres=[{"id": i, "label": G[i]} for i in (10762, 10751)])
        if generos_tv: ps["with_genres"] = "10765|9648|18"; fs.update(includeGenres=[{"id": i, "label": G[i]} for i in (10765, 9648, 18)], genreJoinMode="or")
    if kw: ps["with_keywords"] = ("," if y else "|").join(map(str, kw)); fs.update(withKeywords=[{"id": i, "label": K[i]} for i in kw], keywordJoinMode=j)
    if pais: ps["with_origin_country"] = pais; fs["originCountry"] = pais
    if prov:
        ps.update({"watch_region": "US", "with_watch_providers": "|".join(map(str, prov[1])), "with_watch_monetization_types": "flatrate|free|ads"})
        fs.update(watchRegion="US", watchProviders=[{"id": i, "label": prov[0]} for i in prov[1]], providerJoinMode="or")
    if votos: ps["vote_count.gte"] = votos; fs["voteCountMin"] = votos
    i = f"tmdb.discover.{tipo}.terror_{slug.replace('-', '_')}_{'p' if peli else 's'}"
    cats.append({"id": i, "type": tipo, "name": nombre, "enabled": True, "showInHome": False, "source": "tmdb", "cacheTTL": 43200,
                 "metadata": {"description": f"TMDB Discover ({'movie' if peli else 'tv'})", "discover": {"version": 2, "source": "tmdb", "mediaType": "movie" if peli else "tv", "params": ps, "formState": fs}}})
    return tipo, i
def carpeta(fila, slug, titulo, fuentes):
    src = [{"addonId": "aio-metadata", "type": t, "catalogId": i} for t, i in fuentes]
    return {"id": f"terror.{fila}.{slug}", "title": titulo, "coverImageUrl": f"{BASE}{fila}/{slug}.jpg", "focusGifEnabled": False, "tileShape": "POSTER", "hideTitle": True,
            "sources": [{"provider": "addon", **s} for s in src], "catalogSources": src}
def fila(i, titulo, cs): cols.append({"id": f"terror.{i}", "title": titulo, "pinToTop": True, "focusGlowEnabled": True, "viewMode": "TABBED_GRID", "showAllTab": False, "folders": cs})

fila("novedades", "Lo más nuevo", [carpeta("novedades", "peliculas", "Películas", [cat("nuevas", "movie", "Terror nuevo: películas", dias=365, votos=5)]),
                                   carpeta("novedades", "series", "Series", [cat("nuevas", "series", "Terror nuevo: series", dias=730)])])
fila("streaming", "Streaming", [carpeta("streaming", s, n, [cat(s, "movie", f"{n}: películas", prov=(n, p), votos=3), cat(s, "series", f"{n}: series", prov=(n, p))]) for s, n, p in (
    ("shudder", "Shudder", [99, 204, 2049]), ("netflix", "Netflix", [8, 1796]), ("prime-video", "Prime Video", [9, 613, 2100]), ("hbo-max", "HBO Max", [1899, 1825]),
    ("hulu", "Hulu", [15]), ("peacock", "Peacock", [386, 387]), ("paramount", "Paramount+", [2303, 2616, 582, 633, 1853]), ("apple-tv", "Apple TV", [350, 2243]))])
fila("generos", "Subgéneros", [carpeta("generos", s, n, [cat(s, "movie", f"{n}: películas", p, votos=10), cat(s, "series", f"{n}: series", t, y=y, generos_tv=not y)]) for s, n, p, t, y in (
    ("slasher", "Slasher", [12339, 233450], [12339], False),
    ("sobrenatural", "Sobrenatural", [6152, 256183, 185408, 9853], [256183, 185408], False),
    ("zombis", "Zombis", [12377, 186565, 10327], [12377, 186565], False),
    ("vampiros", "Vampiros", [3133, 9259, 174878, 166720], [3133, 9259, 174878, 166720], False),
    ("casas-embrujadas", "Casas embrujadas", [3358, 10224, 162846, 230191, 3350], [3358, 10224, 230191, 3350], False),
    ("posesion", "Posesión", [161261, 2626, 9712, 159940, 10114], [161261, 2626, 159940], False),
    ("brujas", "Brujas", [616, 40931, 162806, 177894, 177901], [315058, 616], True),
    ("hombres-lobo", "Hombres lobo", [12564, 180084], [12564], False),
    ("criaturas", "Criaturas", [1299, 13031, 158126, 11100, 33696, 223059], [315058, 1299], True),
    ("psicologico", "Psicológico", [295907, 157902, 12565], [295907], False),
    ("found-footage", "Found footage", [163053], [163053], False),
    ("terror-folk", "Terror folk", [209568, 11083, 162745], [209568], False),
    ("terror-espacial", "Terror espacial", [9951, 9882, 14909, 191586, 15250, 4862], [315058, 9951], True))])
fila("continentes", "Por continente", [carpeta("continentes", s, n, [cat(s, "movie", f"{n}: películas", pais=p, votos=v), cat(s, "series", f"{n}: series", pais=p)]) for s, n, p, v in (
    ("norteamerica", "Norteamérica", "US|CA", 10),
    ("latinoamerica", "Latinoamérica", "MX|AR|BR|CL|CO|PE|UY|VE|EC|BO|PY|CR|PA|GT|CU|DO|PR|HN|NI|SV", 3),
    ("europa", "Europa", "GB|IE|ES|FR|IT|DE|PT|NL|BE|AT|CH|SE|NO|DK|FI|IS|PL|CZ|SK|HU|RO|BG|GR|RS|HR|SI|EE|LV|LT|UA|RU", 5),
    ("asia", "Asia", "JP|KR|CN|HK|TW|TH|ID|IN|MY|PH|SG|VN|KH|LA|MM|KZ|IR|IL|TR|SA|AE", 5),
    ("africa", "África", "ZA|NG|EG|MA|KE|GH|TN|DZ|SN|ET|UG|CM|CI|CD|RW|TZ|ZW", 0),
    ("oceania", "Oceanía", "AU|NZ|PG|FJ", 0))])

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    for n, d in (("1-aiometadata-catalogos.json", {"version": 1, "exportedAt": "2026-12-27T20:45:00.000Z", "catalogs": cats}), ("2-nuvio-carpetas.json", cols)):
        json.dump(d, open(os.path.join(out, n), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    ids = {(c["type"], c["id"]) for c in cats}; usados = [(s["type"], s["catalogId"]) for c in cols for f in c["folders"] for s in f["catalogSources"]]
    assert len(ids) == len(cats) and set(usados) == ids, "catálogos y carpetas no coinciden"
    print(len(cats), "catálogos,", sum(len(c["folders"]) for c in cols), "carpetas")
