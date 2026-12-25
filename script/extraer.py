"""Descarga la cartelera de los cines del Perú. Uso: python extraer.py && python generar.py
Si una cadena falla, se conserva su lectura anterior y se informa; las demás siguen."""
import datetime as dt, html, json, pathlib, re, time
import requests

OUT = pathlib.Path(__file__).parent / "datos"
OUT.mkdir(exist_ok=True)
LIMA = dt.timezone(dt.timedelta(hours=-5))
S = requests.Session()
S.headers["User-Agent"] = "cartelera-lima/1.0"


def get(url, **k):
    time.sleep(0.3)
    r = S.request(k.pop("method", "GET"), url, timeout=40, **k)
    r.raise_for_status()
    return r


def cineplanet():
    b = "https://www.cineplanet.com.pe/api/v1-web/cache/"
    C, M, F = (get(b + p).json() for p in ("cinemascache", "moviescache", "sessioncache"))
    ses = {s["id"]: s for s in F["sessions"]}
    cines = {c["ID"]: c for c in C["cinemas"]}
    pelis = []
    for m in M["movies"]:
        fs = [[c["cinemaId"], ses[i]["showtime"][:16], "/".join(ses[i]["languages"]), "+".join(ses[i]["formats"])]
              for c in m["cinemas"] if c["cinemaId"] in cines for d in c["dates"] for i in d["sessions"] if i in ses]
        pelis.append(dict(titulo=m["title"], estreno=(m["OpeningDate"] or "")[:10], proximamente=m["isComingSoon"],
                          preventa=m["isPreSale"], genero=m["genre"], clasif=m["ratingDescription"], min=m["runTime"],
                          sinopsis=m["synopsis"], img=m["posterUrl"] + "&width=379" if m.get("posterUrl") else None, funciones=fs))
    return dict(cines=[dict(id=c["ID"], nombre=c["name"], direccion=c["address"], distrito=c["secondAddress"], ciudad=c["city"])
                       for c in cines.values()], peliculas=pelis)


def next_texto(url):
    t = get(url)
    t.encoding = "utf-8"
    out = []
    for m in re.finditer(r"self\.__next_f\.push\((\[.*?\])\)</script>", t.text, re.S):
        try:
            v = json.loads(m[1])
            out.append(v[1] if len(v) > 1 and isinstance(v[1], str) else "")
        except ValueError:
            pass
    return "".join(out)


def cinemark():
    b, dec = "https://www.cinemark-peru.com", json.JSONDecoder()
    slugs = ["cinemark-asia", "Cinemark-Chorrillos-Cenco-Lima-Sur", "cinemark-gamarra", "cinemark-jockey-plaza",
             "cinemark-mallplaza-angamos", "cinemark-mallplaza-bellavista", "cinemark-mallplaza-comas",
             "cinemark-megaplaza", "cinemark-san-miguel", "cinemark-mall-aventura-arequipa",
             "cinemark-outlet-arauco-arequipa", "cinemark-mallplaza-huancayo", "cinemark-mallplaza-piura",
             "cinemark-mallplaza-trujillo", "cinemark-open-plaza-huanuco"]
    cines = []
    for s in slugs:
        t = next_texto(f"{b}/cartelera/{s}")
        a = t.index('"selectedTheater":') + 18
        th = dec.raw_decode(t, a)[0]
        d = dec.raw_decode(t, t.index('"initialData":', a) + 14)[0]
        dias = [dict(date=x["date"], movies=[dict(t=m["movieName"], r=m["rating"], img=m.get("src"), f=[
                    [z["sessionDateTime"][:16], z["language"]["name"], "+".join(f["name"] for f in z["formats"])]
                    for c in m["categories"] for z in c["sessions"]]) for m in x["movies"]])
                for v in d.values() if isinstance(v, list) for x in v]
        cines.append(dict(nombre=th["name"], direccion=th["address"], ciudad=th["city"], dias=dias))
    t, pelis = next_texto(b + "/"), {}
    for m in re.finditer(r'\{"id":"[0-9a-f-]{36}","rating"', t):
        o = dec.raw_decode(t, m.start())[0]
        if o.get("openingDate"):
            pelis[o["slug"]] = dict(titulo=o["title"], estado=o["status"], fecha=o["openingDate"], dur=o["duration"], clasif=o["rating"], img=o.get("src"))
    return dict(cines=cines, peliculas=list(pelis.values()))


def cinepolis():
    b = "https://cinepolis.com.pe"
    d = dict(Cinemas=[])
    for ciudad in ("lima-peru", "arequipa-peru", "pucallpa-peru"):
        r = get(b + "/Cartelera.aspx/GetNowPlayingByCity", method="POST", json=dict(claveCiudad=ciudad, esVIP=False))
        d["Cinemas"] += r.json()["d"]["Cinemas"]
    h = get(b + "/proximos-estrenos").text
    img = {html.unescape(a): u for u, a in re.findall(r"<img src='(https://static[^']+)' alt='(.*?)'>", h)}
    t = re.sub(r"(?s)<(script|style).*?</\1>", "", h)
    return dict(cartelera=d, img=img, proxTexto=re.sub(r"\s*\n\s*", "", html.unescape(re.sub(r"<[^>]+>", "", t))))


def devalue(a):
    memo = {}

    def h(i):
        if i < 0:
            return None
        if i in memo:
            return memo[i]
        v = a[i]
        if isinstance(v, dict):
            memo[i] = o = {}
            o.update((k, h(x)) for k, x in v.items())
        elif isinstance(v, list) and v and isinstance(v[0], str):
            o = (h(v[1]) if isinstance(v[1], int) else v[1]) if len(v) == 2 else None
        elif isinstance(v, list):
            memo[i] = o = []
            o.extend(h(x) for x in v)
        else:
            o = v
        memo[i] = o
        return o
    return h(0)


def grupostar(base):
    slugs = {p["slug"] for p in get(base + "/", headers={"Accept": "application/json"}).json()["presentations"]}
    if not slugs:
        raise RuntimeError("no se encontró la lista de películas")
    pelis, hoy = [], dt.datetime.now(LIMA).date().isoformat()
    for s in sorted(slugs):
        nodos = [n for n in get(f"{base}/peliculas/{s}/__data.json").json()["nodes"] if n and n.get("data")]
        p = devalue(nodos[-1]["data"]).get("presentation")
        if p:
            pelis.append(dict(titulo=p["name"], desde=p["from"], dur=p["duration"], clasif=(p["rating"] or {}).get("code"),
                              img=base + p["urlImage"] if p.get("urlImage") else None,
                              f=[[t["branchName"], t["date"], t["time"][:5]] for t in p["showTimes"] or [] if t["date"] >= hoy]))
    return dict(pelis=pelis)


def cinerama():
    b, out = "https://www.cinerama.com.pe", []
    for c in json.loads(get(b + "/assets/ajax/obtener_cartelera.php").content.decode("utf-8-sig").strip()):
        t, cines = get(f"{b}/pelicula_cine/{c['codigo']}").text, []
        for k in t.split('class="cine-card')[1:]:
            n = re.sub(r"<[^>]+>|\s+", " ", re.search(r"(?s)<h3.*?</h3>", k)[0])
            n = " ".join(n.split())
            cines.append(dict(cine=n, h=[" ".join(x) for x in re.findall(
                r'(?s)showtime-chip.*?<span>([^<]+)</span>\s*<span[^>]*>([^<]*)</span>', k)]))
        out.append(dict(titulo=c["nombre"], estreno=c["fecha_estreno"], genero=c["genero"], dur=c["duracion"], cines=cines))
    return dict(pelis=out)


def funciones(d):
    """Indica si la lectura trae al menos un horario."""
    return (any(p.get("funciones") or p.get("f") or p.get("cines") for p in d.get("peliculas", []) + d.get("pelis", []))
            or any(m["f"] for c in d.get("cines", []) for z in c.get("dias", []) for m in z["movies"])
            or any(c["Dates"] for c in d.get("cartelera", {}).get("Cinemas", [])))


def con_reintento(f):
    """Un segundo intento ante respuestas vacías o cortes; un rechazo de la web (4xx) se respeta."""
    try:
        return f()
    except requests.HTTPError as e:
        if e.response.status_code < 500:
            raise
    except (ValueError, requests.ConnectionError, requests.Timeout):
        pass
    time.sleep(15)
    return f()


if __name__ == "__main__":
    F = dict(cineplanet=cineplanet, cinemark=cinemark, cinepolis=cinepolis, cinerama=cinerama,
             cinestar=lambda: grupostar("https://www.cinestar.com.pe"), movietime=lambda: grupostar("https://www.movietime.com.pe"))
    ok = 0
    for n, f in F.items():
        p = OUT / f"{n}.json"
        try:
            d = con_reintento(f)
            if not funciones(d):
                raise RuntimeError("respondió sin funciones")
            d["capturado"] = dt.datetime.now(LIMA).isoformat(timespec="minutes")
            p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
            ok += 1
            print("OK   ", n)
        except Exception as e:
            # se conserva la lectura anterior: generar.py descarta lo pasado y avisa de su fecha
            print("FALLA", n, type(e).__name__, str(e)[:150])
    if not ok:
        raise SystemExit("Ninguna cadena respondió")
