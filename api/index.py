import json, os, sys, time
from http.server import BaseHTTPRequestHandler
from urllib.error import HTTPError
from urllib.parse import urlparse, parse_qs, quote
from urllib.request import Request, urlopen

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import escrutinio as E

MODULOS = ("parametros", "claves", "elgamal", "prueba_conocimiento_0", "escrutinio")

def db(metodo, ruta, datos=None, prefer="return=minimal"):
    k = os.environ["SUPABASE_KEY"]  # publicable: las políticas exigen además APP_SECRET
    req = Request(os.environ["SUPABASE_URL"].rstrip("/") + "/rest/v1/" + ruta,
                  None if datos is None else json.dumps(datos).encode(),
                  {"apikey": k, "Authorization": "Bearer " + k, "x-helios-secret": os.environ["APP_SECRET"],
                   "Content-Type": "application/json",
                   "Prefer": prefer}, method=metodo)
    with urlopen(req, timeout=20) as r:
        t = r.read()
        return json.loads(t) if t else None

def eleccion():
    filas = db("GET", "eleccion?id=eq.1")
    return filas[0] if filas else None

def tablero():
    return {"eleccion": eleccion(), "admins": db("GET", "admins?order=nombre"),
            "votos": [f["voto"] for f in db("GET", "votos?select=voto&order=nombre")]}

def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)

def clave_ok(c, variable):
    exigir(os.environ.get(variable) and c.get("codigo") == os.environ[variable], "Código incorrecto.")

def accion(c):
    a, e = c.get("accion"), eleccion()
    nombre = " ".join(str(c.get("nombre", "")).split())[:40]
    if a == "nueva":
        clave_ok(c, "CLAVE_DOCENTE")
        db("DELETE", "votos?nombre=not.is.null")
        db("DELETE", "admins?nombre=not.is.null")
        db("POST", "eleccion", {"id": 1, "ronda": int(time.time()), "fase": "registro", "resultado": None,
                                **{k: str(c[k])[:120] for k in ("pregunta", "opcion0", "opcion1")}}, "resolution=merge-duplicates")
        return
    exigir(e, "Todavía no hay una elección.")
    if a == "fase":
        clave_ok(c, "CLAVE_DOCENTE")
        antes = {"abierta": "registro", "cerrada": "abierta"}
        exigir(antes.get(c.get("fase")) == e["fase"], "Ese cambio de fase no es posible.")
        exigir(db("GET", "admins?select=nombre"), "Falta al menos un administrador.")
        db("PATCH", "eleccion?id=eq.1", {"fase": c["fase"]})
    elif a == "admin":
        clave_ok(c, "CODIGO_ADMIN")
        exigir(e["fase"] == "registro" and nombre, "El registro de claves está cerrado o falta el nombre.")
        E.clave_conjunta([c])
        db("POST", "admins", {"nombre": nombre, "h": c["h"]})
    elif a == "votar":
        exigir(e["fase"] == "abierta", "La votación no está abierta.")
        v = c["voto"]
        v["nombre"] = " ".join(str(v["nombre"]).split())[:40]
        exigir(v["nombre"], "Escribe tu nombre.")
        exigir(E.voto_valido(v, E.clave_conjunta(db("GET", "admins"))), "La prueba del voto no es válida.")
        db("POST", "votos", {"nombre": v["nombre"].lower(), "alfa": str(v["alfa"]), "voto": v})
    elif a == "parcial":
        clave_ok(c, "CODIGO_ADMIN")
        exigir(e["fase"] == "cerrada", "La votación aún no se ha cerrado.")
        t = tablero()
        adm = next((x for x in t["admins"] if x["nombre"] == nombre), None)
        exigir(adm and E.parcial_valido(adm["h"], E.sumar(t["votos"])[0], c["parcial"]),
               "Descifrado rechazado: usa el mismo dispositivo con que registraste la clave.")
        db("PATCH", "admins?nombre=eq." + quote(nombre), {"parcial": c["parcial"]})
        t = tablero()
        if all(x["parcial"] for x in t["admins"]):
            db("PATCH", "eleccion?id=eq.1", {"resultado": E.auditar(t)})
    else:
        exigir(False, "Acción desconocida.")

class handler(BaseHTTPRequestHandler):
    def responder(self, estado, cuerpo, tipo="application/json"):
        self.send_response(estado)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write((cuerpo if isinstance(cuerpo, str) else json.dumps(cuerpo)).encode())

    def do_GET(self):
        s = parse_qs(urlparse(self.path).query)
        try:
            if "py" in s:
                m = s["py"][0]
                exigir(m in MODULOS, "Módulo desconocido.")
                with open(os.path.join(RAIZ, m + ".py"), encoding="utf-8") as f:
                    return self.responder(200, f.read(), "text/plain")
            if "tablero" in s:
                return self.responder(200, tablero())
            self.responder(200, {
                "eleccion": eleccion(),
                "admins": [{"nombre": a["nombre"], "h": a["h"], "listo": bool(a["parcial"])}
                           for a in db("GET", "admins?order=nombre")],
                "votos": len(db("GET", "votos?select=nombre"))})
        except Exception as ex:
            self.responder(500, {"error": str(ex)})

    def do_POST(self):
        try:
            accion(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.responder(200, {"ok": True})
        except HTTPError as ex:
            self.responder(409 if ex.code == 409 else 500,
                           {"error": "Ese nombre o boleta ya está registrado." if ex.code == 409 else "Error de Supabase."})
        except Exception as ex:
            self.responder(400, {"error": str(ex)})
