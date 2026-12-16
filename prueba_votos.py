# ==============================================================================
# 1. MÓDULOS Y LIBRERÍAS NECESARIAS
# ==============================================================================

import time
from prueba_conocimiento_0 import prueba_zkp
from prueba_conocimiento_0 import verificacion
from parametros import parametros_completos
from claves import generar_claves
from claves import verificar_par_claves
from elgamal import cifrar_voto
from urna_virtual import sumar_urna
from urna_virtual import auditar_eleccion
from urna_virtual import descifrar_conteo
from generar_votos import generar_votos_txt

# ==============================================================================
# 2. INICIALIZACIÓN
# ==============================================================================

t0 = time.perf_counter()
# Parámetros y claves
q, p, g = parametros_completos(512)
x, h = generar_claves(q, p, g)
verificacion_claves = verificar_par_claves(x, h, q, p, g)
t_config = time.perf_counter() - t0

# Verificación de claves
if verificacion_claves == True:
    print("Las claves son válidas.")

else:
    print("Las claves no son válidas.")

# Creación de la urna
urna = []

# Contadores
rechazados = 0
esperados_1 = 0
esperados_0 = 0
procesados = 0

# Acumuladores de tiempo por etapa
t_cifrado = 0.0
t_zkp = 0.0
t_verif = 0.0

# ==============================================================================
# 3. LECTURA DE VOTOS Y ZKP
# ==============================================================================

# Generación de votos

generar_votos_txt(total_votos=10000, prob_uno=53, total_trampas=50)

# Lectura de votos
with open("votos.txt", "r", encoding="utf-8") as archivo:
    for id_votante, linea in enumerate(archivo, start=1):
        texto = linea.strip()
        if not texto:
            continue

        procesados += 1
        m = int(texto)

        # Cifrar el voto
        t0 = time.perf_counter()
        cifrado, r = cifrar_voto(m, h, q, p, g)
        t_cifrado += time.perf_counter() - t0
        alpha, beta = cifrado

        # Generar Prueba ZKP
        t0 = time.perf_counter()
        datos_publicos_prueba = prueba_zkp(m, g, h, q, p, alpha, beta, r)
        t_zkp += time.perf_counter() - t0

        # Verificación de la prueba ZKP
        t0 = time.perf_counter()
        resultado_verificacion = verificacion(g, h, q, p, alpha, beta, datos_publicos_prueba)
        t_verif += time.perf_counter() - t0

        if resultado_verificacion == True:
            urna.append({"votante": id_votante, "cifrado": cifrado, "prueba": datos_publicos_prueba})

            if m == 0:
                esperados_0 += 1
            else:
                esperados_1 += 1

        else:
            rechazados += 1

        del m, r

# ==============================================================================
# 3. ESCRUTINIO HOMOMÓRFICO, AUDITORÍA Y PRUEBA DE SABOTAJE 
# ==============================================================================

# Total votos
t0 = time.perf_counter()
cifrado_total = sumar_urna(urna, p)
t_suma = time.perf_counter() - t0

# Descifrar votos
t0 = time.perf_counter()
votos_1, votos_0 = descifrar_conteo(cifrado_total, x, p, g, len(urna))
t_descifrado = time.perf_counter() - t0

# Auditoría
t0 = time.perf_counter()
veredicto_auditoria = auditar_eleccion(urna, cifrado_total, g, h, q, p)
t_auditoria = time.perf_counter() - t0

t_total = t_config + t_cifrado + t_zkp + t_verif + t_suma + t_descifrado + t_auditoria

# ==============================================================================
# 4. RESULTADOS DEL ESCRUTINIO HOMOMÓRFICO, AUDITORÍA Y PRUEBA DE SABOTAJE
# ==============================================================================

escrutinio_ok = (votos_1 == esperados_1) and (votos_0 == esperados_0)

print("\n" + "=" * 55)
print(f"TABLA 1 - RESULTADOS ({procesados} VOTANTES | 512 BITS)")
print("=" * 55)
print(f"Votantes procesados: {procesados}")
print(f"Boletas válidas:     {len(urna)}")
print(f"Votos 0:             {votos_0} (Esperado: {esperados_0})")
print(f"Votos 1:             {votos_1} (Esperado: {esperados_1})")
print(f"Rechazados (ZKP):    {rechazados}")
print(f"Escrutinio:          {'Correcto' if escrutinio_ok else 'Incorrecto'}")
print(f"Auditoría pública:   {veredicto_auditoria}")

print("\n" + "=" * 55)
print("TABLA 2 - TIEMPOS POR ETAPA (SEGUNDOS)")
print("=" * 55)
print(f"Configuración:       {t_config:.6f}")
print(f"Cifrado:             {t_cifrado:.6f}")
print(f"Generación ZKP:      {t_zkp:.6f}")
print(f"Verificación ZKP:    {t_verif:.6f}")
print(f"Suma homomórfica:    {t_suma:.6f}")
print(f"Descifrado final:    {t_descifrado:.6f}")
print(f"Auditoría completa:  {t_auditoria:.6f}")
print(f"Total computacional: {t_total:.6f}")

# ==============================================================================
# 5. SIMULACIÓN DE ATAQUE DE ADMINISTRADOR
# ==============================================================================
alfa_0, beta_0 = urna[0]["cifrado"]
urna[0]["cifrado"] = (alfa_0, (beta_0 + 1) % p)
print("\n--- PRUEBA DE ATAQUE DE ADMINISTRADOR ---")
print("Auditoría tras manipulación:", auditar_eleccion(urna, cifrado_total, g, h, q, p))
