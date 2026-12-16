# ==============================================================================
# 1. GENERACIÓN DE PARAMETROS PARA EL GRUPO G
# ==============================================================================

# Librerías necesarias

import secrets                                                                  # Generador de números pseudoaleatorios 
import gmpy2                                                                    # Verificador de condiciones

# Generar parámetros q (tamaños), p (módulo) y g (generador)

def generar_q_p(bits_magnitud_primo_p):                                         # El argumento es el tamaño en bits de p
                                                                                
    if bits_magnitud_primo_p < 3:                                               # Verificación (preventiva) de tamaño al menos de 3 bits                   
        raise ValueError("El tamaño debe ser de al menos 3 bits.")

    bits_magnitud_primo_q = bits_magnitud_primo_p-1                             # El parametro q tiene un bit menos que p en tamaño

    while True:

        q = secrets.randbits(bits_magnitud_primo_q)                             # Generar un número pseudoaleatorio criptográficamente seguro
        q |= (1 << (bits_magnitud_primo_q - 1)) | 1                             # Forzar longitud exacta y evitar que sea par (primer y último bit iguales a 1)

        if q > 3 and q%3 == 1:                                                  # Si se cumple, p = 2*q+1 = 0 mod(3), luego, q no es primo
            continue

        if gmpy2.is_prime(q):                                                   # Verificación de que q es primo (pseudoprimo realmente)
            p = 2*q+1

            if gmpy2.is_prime(p):                                               # Verificar si p = 2*q+1 es primo seguro
                return [int(q), int(p)]

# Generar el generador del subgrupode tamaño q módulo p

def generar_g(q, p):

    for h in range(2, p):                                                       

        g = pow(h, 2, p)                                                        # Candidato a g

        if g > 1 and pow(g, q, p) == 1:                                         # Condiciones para g
            return g

# Parámetros completos

def parametros_completos(bits_magnitud_primo_p):

    vector_q_p = generar_q_p(bits_magnitud_primo_p)                             # Parámetro q y p
    g = generar_g(vector_q_p[0], vector_q_p[1])                                 # Parámetro g
    vector_q_p.append(g)                                                        

    parametros = vector_q_p                                                     # Vector (lista) con parámetros completos

    return parametros

# ==============================================================================
# 2. OPERACIONES BÁSICAS PARA EL GRUPO G
# ==============================================================================

# Multiplicación módulo p

def multiplicacion_modulo_p(a, b, p):
    r = (a*b)%p

    return r

# Exponenciación módulo p

def exp_modulo_p(a, b, p):
    r = pow(a, b, p)

    return r

# Inverso módulo p

def inverso_modulo_p(a, p):
    r = pow(a, -1, p)

    return r

# Generar un número aleatorio menor que q

def random_num_q(q):

    if q <= 2:                                                                      
        raise ValueError("El valor de q debe ser q>2.")

    random_num = 1 + secrets.randbelow(q-1)

    return random_num

