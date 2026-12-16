# ==============================================================================
# 1. MÓDULOS Y LIBRERÍAS NECESARIAS
# ==============================================================================

from parametros import exp_modulo_p 
from parametros import random_num_q
from parametros import multiplicacion_modulo_p
from parametros import inverso_modulo_p
import hashlib

# ==============================================================================
# 2. FUNCIONES AUXILIARES
# ==============================================================================

# Rama real
def rama_real(g, h, q, p):

    # Generar un número aleatorio w
    w = random_num_q(q)

    # Calcular a_0 = g^w mod p
    a = exp_modulo_p(g, w, p)

    # Calcular b_0 = h^w mod p
    b = exp_modulo_p(h, w, p)

    return a, b, w

# Rama trampa
def rama_trampa(g, h, q, p, alpha, beta):

    # Generar z como un número pseudoaleatorio
    z = random_num_q(q)

    # Generar c como un número pseudoaleatorio
    c = random_num_q(q)

    # Calcular a_1 (despeje hacia atrás)
    alpha_c_inverso = inverso_modulo_p(exp_modulo_p(alpha, c, p), p)
    a = multiplicacion_modulo_p(exp_modulo_p(g, z, p), alpha_c_inverso, p)

    # Calcular b_1 (despeje hacia atrás)
    beta_c_inverso = inverso_modulo_p(exp_modulo_p(beta, c, p), p)
    b = multiplicacion_modulo_p(exp_modulo_p(h, z, p), beta_c_inverso, p)

    return a, b, c, z

# Calcular el Hashing con módulo
def hash_mod(alpha, beta, a_0, b_0, a_1, b_1, q):

    # Definimos el SHA-256
    sha = hashlib.sha256()

    # Unir los 6 valores separados 
    valores = f"{alpha}|{beta}|{a_0}|{b_0}|{a_1}|{b_1}"

    # Convertir el texto a bytes y calcular el hash
    sha.update(valores.encode("utf-8"))

    # Pasar el resultado de hexadecimal a entero y aplicar módulo q
    hash_entero = int(sha.hexdigest(), 16)
    resultado_hash_mod = hash_entero % q

    return resultado_hash_mod

# Cerrar la rama 
def cierre_rama(c, c_trampa, w, r, q):

    # Calcular c_0
    c_real = (c-c_trampa) % q

    # Calcular z_0
    z_real = (w+(c_real*r)) % q

    return c_real, z_real

# ==============================================================================
# 3. GENERAR Y VERIFICAR LA PRUEBA COMPLETA
# ==============================================================================

def prueba_zkp(m, g, h, q, p, alpha, beta, r):
    
    # Se vota 0
    if m == 0:

        # calcular beta_1
        beta_1 = multiplicacion_modulo_p(beta, inverso_modulo_p(g, p), p)

        # Desempaquetamos directo en las variables finales
        a_0, b_0, w = rama_real(g, h, q, p)
        a_1, b_1, c_1, z_1 = rama_trampa(g, h, q, p, alpha, beta_1)


        # Hashing
        c = hash_mod(alpha, beta, a_0, b_0, a_1, b_1, q)

        # Cierre de la rama (en este caso 0)
        c_0 = cierre_rama(c, c_1, w, r, q)[0]
        z_0 = cierre_rama(c, c_1, w, r, q)[1]

    # Se vota 1
    else:

        # calcular beta_1
        beta_1 = multiplicacion_modulo_p(beta, inverso_modulo_p(g, p), p)

        # Desempaquetamos directo en las variables finales
        a_1, b_1, w = rama_real(g, h, q, p)
        a_0, b_0, c_0, z_0 = rama_trampa(g, h, q, p, alpha, beta)

        # Hashing
        c = hash_mod(alpha, beta, a_0, b_0, a_1, b_1, q)

        # Cierre de la rama (en este caso 1)
        c_1 = cierre_rama(c, c_0, w, r, q)[0]
        z_1 = cierre_rama(c, c_0, w, r, q)[1]

    # Resultados

    data_publica = {"a_0": a_0, "b_0": b_0, "c_0": c_0, "z_0": z_0, "a_1": a_1, "b_1": b_1, "c_1": c_1, "z_1": z_1}

    return data_publica

# Verificación

def verificacion(g, h, q, p, alpha, beta, prueba):

    # Comprobar pertenencia al grupo y representación de los escalares.
    if not isinstance(prueba, dict):
        return False
    for nombre in ("a_0", "b_0", "a_1", "b_1", "c_0", "z_0", "c_1", "z_1"):
        if nombre not in prueba or type(prueba[nombre]) is not int:
            return False
    for elemento in (alpha, beta, prueba["a_0"], prueba["b_0"],
                     prueba["a_1"], prueba["b_1"]):
        if type(elemento) is not int or not 1 <= elemento < p:
            return False
        if exp_modulo_p(elemento, q, p) != 1:
            return False
    for nombre in ("c_0", "z_0", "c_1", "z_1"):
        if not 0 <= prueba[nombre] < q:
            return False

    a_0, b_0, c_0, z_0 = prueba["a_0"], prueba["b_0"], prueba["c_0"], prueba["z_0"]
    a_1, b_1, c_1, z_1 = prueba["a_1"], prueba["b_1"], prueba["c_1"], prueba["z_1"]
    beta_1 = multiplicacion_modulo_p(beta, inverso_modulo_p(g, p), p)

    # Verificar que los retos suman el Hash global (Fiat-Shamir)
    c_esperado = hash_mod(alpha, beta, a_0, b_0, a_1, b_1, q)
    if (c_0 + c_1) % q != c_esperado:
        return False

    # Verificación rama 0
    if exp_modulo_p(g, z_0, p) != multiplicacion_modulo_p(a_0, exp_modulo_p(alpha, c_0, p), p):
        return False

    if exp_modulo_p(h, z_0, p) != multiplicacion_modulo_p(b_0, exp_modulo_p(beta, c_0, p), p):
        return False

    # Verificación rama 1
    if exp_modulo_p(g, z_1, p) != multiplicacion_modulo_p(a_1, exp_modulo_p(alpha, c_1, p), p):
        return False
    
    if exp_modulo_p(h, z_1, p) != multiplicacion_modulo_p(b_1, exp_modulo_p(beta_1, c_1, p), p):
        return False

    return True



