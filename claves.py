# ==============================================================================
# 1. MÓDULOS NECESARIOS
# ==============================================================================

from parametros import random_num_q
from parametros import exp_modulo_p


# ==============================================================================
# 2. GENERACIÓN DE CLAVES
# ==============================================================================

# Generar la clave privada

def generar_clave_privada(q):

    x = random_num_q(q)

    return x


# Generar la clave pública

def generar_clave_publica(x, g, p):

    h = exp_modulo_p(g, x, p)

    return h


# Generar el par de claves

def generar_claves(q, p, g):

    x = generar_clave_privada(q)

    h = generar_clave_publica(x, g, p)

    return x, h


# ==============================================================================
# 3. VERIFICACIÓN DE CLAVES
# ==============================================================================

# Verificar que la clave pública pertenece al grupo G y que no es el elemento neutro

def verificar_clave_publica(h, q, p):

    if not 1 < h < p:
        return False

    if exp_modulo_p(h, q, p) != 1:
        return False

    return True

# Verificar que la clave privada y la pública son consistentes

def verificar_par_claves(x, h, q, p, g):

    if not 1 <= x < q:
        return False

    if not verificar_clave_publica(h, q, p):
        return False

    if exp_modulo_p(g, x, p) != h:
        return False

    return True
