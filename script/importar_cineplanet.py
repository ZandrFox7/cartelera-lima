"""Guarda la lectura de cineplanet_navegador.js. Uso: python script/importar_cineplanet.py <archivo>"""
import datetime as dt, json, pathlib, sys

from extraer import OUT, funciones

d = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
if isinstance(d, list):  # resultado de herramienta: [{"type": "text", "text": ...}]
    d = json.JSONDecoder().raw_decode(d[0]["text"].lstrip())[0]
if isinstance(d, str):
    d = json.loads(d)
edad = dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(d["capturado"].replace("Z", "+00:00"))
n = sum(len(p["funciones"]) for p in d["peliculas"])
if not funciones(d) or len(d["cines"]) < 20:
    raise SystemExit("Lectura incompleta: no se guarda")
if edad > dt.timedelta(hours=6):
    raise SystemExit(f"Lectura antigua ({edad}): no se guarda")
(OUT / "cineplanet.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
print("OK", len(d["cines"]), "cines,", n, "funciones")
