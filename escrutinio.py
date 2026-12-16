"""Varios administradores + verificador. Reutiliza los módulos del proyecto (servidor, navegador y consola)."""
import hashlib, json, sys
from parametros import exp_modulo_p as exp, multiplicacion_modulo_p as mul, inverso_modulo_p as inv, random_num_q
from claves import generar_claves, verificar_clave_publica
from elgamal import cifrar_voto, sumar_cifrados, descifrar_total
from prueba_conocimiento_0 import prueba_zkp, verificacion

# Primo seguro de 2048 bits (RFC 3526, grupo 14). Con 32 bits el voto se podría descifrar.
p = int("ffffffffffffffffc90fdaa22168c234c4c6628b80dc1cd129024e088a67cc74020bbea63b139b22514a08798e3404ddef9519b3cd3a431b302b0a6df25f14374fe1356d6d51c245e485b576625e7ec6f44c42e9a637ed6b0bff5cb6f406b7edee386bfb5a899fa5ae9f24117c4b1fe649286651ece45b3dc2007cb8a163bf0598da48361c55d39a69163fa8fd24cf5f83655d23dca3ad961c62f356208552bb9ed529077096966d670c354e4abc9804f1746c08ca18217c32905e462e36ce3be39e772c180e86039b2783a2ec07a28fb5c55df06f4c52c9de2bcbf6955817183995497cea956ae515d2261898fa051015728e5a8aacaa68ffffffffffffffff", 16)
q = (p - 1) // 2
g = 4

def clave_conjunta(admins):
    h = 1
    for a in admins:
        if not verificar_clave_publica(a["h"], q, p):
            raise ValueError("Clave pública inválida.")
        h = mul(h, a["h"], p)
    return h

def rastreador(v):
    return hashlib.sha256(f'{v["alfa"]}|{v["beta"]}'.encode()).hexdigest()[:12]

def cifrar(nombre, m, admins):
    h = clave_conjunta(admins)
    (a, b), r = cifrar_voto(m, h, q, p, g)
    return {"nombre": nombre, "alfa": a, "beta": b, "prueba": prueba_zkp(m, g, h, q, p, a, b, r)}

def voto_valido(v, h):
    return verificacion(g, h, q, p, v["alfa"], v["beta"], v["prueba"])

def sumar(votos):
    total = (1, 1)
    for v in votos:
        total = sumar_cifrados(total, (v["alfa"], v["beta"]), p)
    return total

def reto(*valores):
    return int(hashlib.sha256("|".join(map(str, valores)).encode()).hexdigest(), 16) % q

# Descifrado parcial con prueba de Chaum-Pedersen: log_g(h) = log_A(d)
def descifrar_parcial(x, votos):
    A = sumar(votos)[0]
    w = random_num_q(q)
    d, a, b = exp(A, x, p), exp(g, w, p), exp(A, w, p)
    return {"d": d, "a": a, "b": b, "z": (w + reto(exp(g, x, p), A, d, a, b) * x) % q}

def parcial_valido(h, A, P):
    if not all(verificar_clave_publica(P[k], q, p) for k in ("d", "a", "b")):
        return False
    c = reto(h, A, P["d"], P["a"], P["b"])
    return (exp(g, P["z"], p) == mul(P["a"], exp(h, c, p), p)
            and exp(A, P["z"], p) == mul(P["b"], exp(P["d"], c, p), p))

def auditar(tablero):
    admins, votos = tablero["admins"], tablero["votos"]
    h = clave_conjunta(admins)
    if len({v["alfa"] for v in votos}) != len(votos):
        raise ValueError("Hay boletas duplicadas.")
    for v in votos:
        if not voto_valido(v, h):
            raise ValueError(f'Prueba inválida en el voto de {v["nombre"]}.')
    A, B = sumar(votos)
    D = 1
    for a in admins:
        if not parcial_valido(a["h"], A, a["parcial"]):
            raise ValueError(f'Descifrado inválido de {a["nombre"]}.')
        D = mul(D, a["parcial"]["d"], p)
    m = mul(B, inv(D, p), p)
    unos = descifrar_total((1, m), 1, q, p, g, len(votos))
    return {"total": len(votos), "opcion0": len(votos) - unos, "opcion1": unos,
            "boletas": [[v["nombre"], rastreador(v)] for v in votos]}

if __name__ == "__main__":  # python escrutinio.py https://tu-app.vercel.app
    from urllib.request import urlopen
    t = json.load(urlopen(sys.argv[1].rstrip("/") + "/api?tablero=1"))
    r = auditar(t)
    print(r)
    print("Coincide con lo publicado:", r == t["eleccion"]["resultado"])
