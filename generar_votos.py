# ==============================================================================
# 1. MÓDULOS Y LIBRERÍAS NECESARIAS
# ==============================================================================

import secrets

# ==============================================================================
# 2. GENERACIÓN DE DATOS ALEATORIOS
# ==============================================================================

def generar_votos_txt(nombre_archivo="votos.txt", total_votos=100, prob_uno=53, total_trampas=2):
    lista_votos = []

    # Generar los votos honestos (0 y 1) con una tendencia realista
    cantidad_validos = total_votos - total_trampas
    for _ in range(cantidad_validos):

        if secrets.randbelow(100) < prob_uno:
            voto = 1 
        
        else: 
            voto = 0

        lista_votos.append(voto)

    # Inyectar votos fraudulentos (distintos de 0 y 1) para probar el filtro ZKP
    opciones_trampa = [2, 3, 5, 10]
    for _ in range(total_trampas):
        lista_votos.append(secrets.choice(opciones_trampa))

    # Mezclar aleatoriamente para que las trampas queden repartidas por todo el archivo
    secrets.SystemRandom().shuffle(lista_votos)

    # Guardar un voto por línea en el .txt
    with open(nombre_archivo, "w", encoding="utf-8") as archivo:
        for voto in lista_votos:
            archivo.write(f"{voto}\n")

    # Datos de control para comparar contra el resultado de tu escrutinio
    unos = lista_votos.count(1)
    ceros = lista_votos.count(0)
    print(f"Archivo '{nombre_archivo}' creado con {total_votos} registros:")
    print(f" - Votos válidos por 1: {unos}")
    print(f" - Votos válidos por 0: {ceros}")
    print(f" - Intentos de fraude:  {total_trampas}")

if __name__ == "__main__":
    generar_votos_txt()