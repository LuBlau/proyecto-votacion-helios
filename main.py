# ==============================================================================
# MINI-HELIOS - VOTACIÓN MÚLTIPLE Y ESCRUTINIO HOMOMÓRFICO
# ==============================================================================
import secrets
import time
import gmpy2

from parametros import parametros_completos, exp_modulo_p
from claves import generar_claves, verificar_par_claves
from elgamal import cifrar_voto, sumar_cifrados, descifrar_total
from prueba_conocimiento_0 import prueba_zkp, verificacion


def leer_entero(mensaje, minimo, maximo=None):
    while True:
        try:
            valor = int(input(mensaje))
        except ValueError:
            print('Ingrese un número entero.')
            continue
        if valor >= minimo and (maximo is None or valor <= maximo):
            return valor
        print('Valor fuera del intervalo permitido.')


def ejecutar_eleccion(n, modo, bits=32, probabilidad_uno=50):
    if n < 1 or modo not in (1, 2) or not 0 <= probabilidad_uno <= 100:
        raise ValueError('Configuración electoral inválida.')

    # 1. Parámetros y claves comunes para toda la elección.
    inicio = time.perf_counter()
    q, p, g = parametros_completos(bits)
    if n >= q:
        raise ValueError('Se requiere N < q. Aumente el tamaño de p.')
    if not (gmpy2.is_prime(p) and gmpy2.is_prime(q) and p == 2*q + 1
            and 1 < g < p and exp_modulo_p(g, q, p) == 1):
        raise ValueError('Parámetros inválidos.')
    x, h = generar_claves(q, p, g)
    if not verificar_par_claves(x, h, q, p, g):
        raise ValueError('Par de claves inválido.')
    tiempo_configuracion = time.perf_counter() - inicio
    print(f'\np = {p}\nq = {q}\ng = {g}\nClave pública h = {h}')

    # 2. Cifrado neutro: representa una suma inicial de cero.
    cifrado_total = (1, 1)
    validos = rechazados = 0
    esperado = 0  # Solo se utiliza para comprobar la simulación.
    tiempos = dict(cifrado=0.0, prueba=0.0, verificacion=0.0, suma=0.0)
    intervalo = max(1, n // 10)

    # 3. Cada votante cifra y demuestra que su voto es binario.
    for i in range(1, n + 1):
        if modo == 1:
            m = leer_entero(f'Votante {i}: voto (0 o 1): ', 0, 1)
        else:
            m = int(secrets.randbelow(100) < probabilidad_uno)

        inicio = time.perf_counter()
        cifrado, r = cifrar_voto(m, h, q, p, g)
        tiempos['cifrado'] += time.perf_counter() - inicio
        alfa, beta = cifrado

        inicio = time.perf_counter()
        prueba = prueba_zkp(m, g, h, q, p, alfa, beta, r)
        tiempos['prueba'] += time.perf_counter() - inicio

        # 4. La verificación no recibe ni el voto m ni el secreto r.
        inicio = time.perf_counter()
        es_valido = verificacion(g, h, q, p, alfa, beta, prueba)
        tiempos['verificacion'] += time.perf_counter() - inicio

        if es_valido:
            inicio = time.perf_counter()
            cifrado_total = sumar_cifrados(cifrado_total, cifrado, p)
            tiempos['suma'] += time.perf_counter() - inicio
            validos += 1
            if modo == 2:
                esperado += m
        else:
            rechazados += 1

        # No se guardan ni se imprimen votos individuales ni sus exponentes.
        del m, r
        if modo == 1 or i % intervalo == 0 or i == n:
            print(f'Procesados: {i}/{n} | Válidos: {validos} | Rechazados: {rechazados}')

    # 5. Descifrar exclusivamente el cifrado acumulado.
    inicio = time.perf_counter()
    unos = descifrar_total(cifrado_total, x, q, p, g, validos)
    tiempo_descifrado = time.perf_counter() - inicio
    ceros = validos - unos

    print('\n' + '=' * 60)
    print('RESULTADO DE LA ELECCIÓN')
    print('=' * 60)
    print(f'Votantes procesados: {n}')
    print(f'Votos válidos:       {validos}')
    print(f'Votos rechazados:    {rechazados}')
    print(f'Votos por 0:         {ceros}')
    print(f'Votos por 1:         {unos}')
    if validos:
        print(f'Porcentajes: 0 = {100*ceros/validos:.2f}% | 1 = {100*unos/validos:.2f}%')
    print(f'Cifrado acumulado:   {cifrado_total}')
    if modo == 2:
        print(f'Suma esperada (simulación): {esperado}')
        print(f'Escrutinio correcto: {unos == esperado}')

    print('\nTIEMPOS DE EJECUCIÓN')
    print(f'Configuración:       {tiempo_configuracion:.6f} s')
    for nombre, tiempo in tiempos.items():
        print(f'{nombre.capitalize():20s} {tiempo:.6f} s')
    print(f'Descifrado final:    {tiempo_descifrado:.6f} s')
    total = tiempo_configuracion + sum(tiempos.values()) + tiempo_descifrado
    print(f'Total computacional: {total:.6f} s (sin entradas ni impresiones)')
    return ceros, unos, rechazados


def main():
    print('=' * 60)
    print('MINI-HELIOS - ELGAMAL EXPONENCIAL')
    print('=' * 60)
    print('1. Votación manual\n2. Simulación automática')
    modo = leer_entero('Seleccione el modo: ', 1, 2)
    n = leer_entero('Cantidad de votantes: ', 1)
    # 32 bits únicamente para pruebas académicas, no para elecciones reales.
    bits = max(32, n.bit_length() + 2)
    ejecutar_eleccion(n, modo, bits)


if __name__ == '__main__':
    main()
