# ==============================================================================
# 1. LIBRERÍAS NECESARIAS
# ==============================================================================

from parametros import random_num_q
from parametros import exp_modulo_p
from parametros import multiplicacion_modulo_p
from parametros import inverso_modulo_p

from claves import verificar_clave_publica


# ==============================================================================
# 2. CIFRADO ELGAMAL EXPONENCIAL
# ==============================================================================

def cifrar_voto(m, h, q, p, g):

    if m not in (0, 1):
        raise ValueError("El voto debe ser 0 o 1.")

    if not verificar_clave_publica(h, q, p):
        raise ValueError("Clave publica invalida.")

    # Exponente aleatorio del cifrado
    r = random_num_q(q)

    # Primera componente: alfa = g^r mod p
    alfa = exp_modulo_p(g, r, p)

    # Segunda componente: beta = g^m * h^r mod p
    g_m = exp_modulo_p(g, m, p)
    h_r = exp_modulo_p(h, r, p)

    beta = multiplicacion_modulo_p(g_m, h_r, p)

    cifrado = (alfa, beta)

    return cifrado, r


# ==============================================================================
# 3. DESCIFRADO ELGAMAL EXPONENCIAL
# ==============================================================================

def descifrar_exponencial(cifrado, x, p):

    alfa, beta = cifrado

    # Calcular el secreto compartido
    s = exp_modulo_p(alfa, x, p)

    # Calcular el inverso multiplicativo modular
    s_inverso = inverso_modulo_p(s, p)

    # Recuperar g^m
    mensaje_exponencial = multiplicacion_modulo_p(
        beta, s_inverso, p
    )

    return mensaje_exponencial


# ==============================================================================
# 4. RECUPERACIÓN DEL VOTO ORIGINAL
# ==============================================================================

def descifrar_voto(cifrado, x, q, p, g):

    if not 1 <= x < q:
        raise ValueError("Clave privada invalida.")

    alfa, beta = cifrado

    for elemento in (alfa, beta):

        if not 1 <= elemento < p:
            raise ValueError("Cifrado invalido.")

        if exp_modulo_p(elemento, q, p) != 1:
            raise ValueError("Cifrado fuera del grupo.")

    mensaje = descifrar_exponencial(cifrado, x, p)

    if mensaje == 1:
        return 0

    elif mensaje == g:
        return 1


# ==============================================================================
# 5. SUMA HOMOMÓRFICA Y RECUPERACIÓN DEL ESCRUTINIO
# ==============================================================================

def sumar_cifrados(cifrado_1, cifrado_2, p):
    alfa_1, beta_1 = cifrado_1
    alfa_2, beta_2 = cifrado_2
    return (multiplicacion_modulo_p(alfa_1, alfa_2, p),
            multiplicacion_modulo_p(beta_1, beta_2, p))


def descifrar_total(cifrado_total, x, q, p, g, n_validos):
    if not 0 <= n_validos < q:
        raise ValueError('La cantidad de votos debe ser menor que q.')
    if not 1 <= x < q:
        raise ValueError('Clave privada invalida.')
    for elemento in cifrado_total:
        if not 1 <= elemento < p or exp_modulo_p(elemento, q, p) != 1:
            raise ValueError('Cifrado total invalido.')

    mensaje = descifrar_exponencial(cifrado_total, x, p)

    # Logaritmo discreto acotado: g^0, g^1, ..., g^n_validos.
    # Una multiplicación modular por iteración.
    potencia = 1
    for total in range(n_validos + 1):
        if potencia == mensaje:
            return total
        potencia = multiplicacion_modulo_p(potencia, g, p)

    raise ValueError('El resultado no pertenece al intervalo de escrutinio.')
