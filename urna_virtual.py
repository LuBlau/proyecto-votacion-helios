# ==============================================================================
# 1. MÓDULOS Y LIBRERÍAS NECESARIAS
# ==============================================================================

from prueba_conocimiento_0 import verificacion
from parametros import multiplicacion_modulo_p
from parametros import exp_modulo_p
from elgamal import descifrar_exponencial

# ==============================================================================
# 2. SUMAR LOS VOTOS DE LA URNA Y DESCIFRAR EL CONTEO
# ==============================================================================

def sumar_urna(urna, p):
    alpha_total = 1
    beta_total = 1

    for boleta in urna:
        alpha_total = multiplicacion_modulo_p(boleta["cifrado"][0], alpha_total, p)
        beta_total = multiplicacion_modulo_p(boleta["cifrado"][1], beta_total, p)

    return alpha_total, beta_total

def descifrar_conteo(cifrado_total, x, p, g, total_boletas):
    descifrar_exp = descifrar_exponencial(cifrado_total, x, p)

    for votos_1 in range(0, total_boletas+1):
        exponencial_mod = exp_modulo_p(g, votos_1, p)

        if exponencial_mod == descifrar_exp:
            return votos_1, total_boletas-votos_1

    else:
        raise ValueError("El conteo no coincide con un número válido de votos.")

# ==============================================================================
# 3. AUDITORÍA
# ==============================================================================
    
def auditar_eleccion(urna, cifrado_total_publicado, g, h, q, p):

    # Verificación de ZKP para cada voto
    for boleta in urna:
        alpha = boleta["cifrado"][0]
        beta = boleta["cifrado"][1]
        prueba = boleta["prueba"]

        if verificacion(g, h, q, p, alpha, beta, prueba) == False:
            return f"Fallo en prueba de conocimiento 0 en el votante {boleta['votante']}."

    # Verificar que coincida el conteo de votos
    suma_votos = sumar_urna(urna, p)

    if suma_votos != cifrado_total_publicado:
        return f"La suma publicada fue alterada."

    return f"Auditoría exitosa"

