# 🗳️ Mini-Helios: Protocolo de Voto Electrónico Verificable

### Universidad Nacional de Colombia Sede Medellín
#### Criptografía y seguridad
##### Integrantes:
- Dylan Stiv López
- Juan David Ruiz
- Luisa Rendón

---

Implementación en Python de una versión simplificada del protocolo de voto electrónico **Helios** (**Variante B**). Este proyecto demuestra cómo combinar **cifrado homomórfico aditivo (ElGamal exponencial)** y **pruebas de conocimiento cero no interactivas (ZKP mediante heurística Fiat-Shamir)** para garantizar la privacidad del voto y la verificabilidad del escrutinio sin necesidad de descifrar papeletas individuales.

## 📋 Características Principales

* **Generación de Parámetros Criptográficos (`parametros.py`):** Construcción de primos seguros ($p = 2q + 1$) y generación del subgrupo cíclico $G$ de orden primo $q$ con generador $g$.
* **Gestión de Claves (`claves.py`):** Generación y validación matemática de claves públicas ($h = g^x \bmod p$) y privadas ($x \in \mathbb{Z}_q^*$).
* **Cifrado Homomórfico (`elgamal.py`):** Implementación de **ElGamal Exponencial**, permitiendo sumar votos cifrados ($\alpha_{\text{total}} = \prod \alpha_i \bmod p$, $\beta_{\text{total}} = \prod \beta_i \bmod p$) y recuperar el total mediante búsqueda acotada del logaritmo discreto.
* **Pruebas de Conocimiento Cero (`prueba_conocimiento_0.py`):** Protocolo $\Sigma$ disyuntivo (prueba OR) transformado con **Fiat-Shamir (SHA-256)** que demuestra que cada voto cifrado corresponde estrictamente a $m \in \{0, 1\}$ sin revelar cuál fue elegido.
* **Simulación y Auditoría (`main.py`):** Interfaz por consola que permite votación manual o simulación automática a gran escala, midiendo tiempos de ejecución y validando la integridad del escrutinio.

## 🏗️ Arquitectura del Proyecto

```text
mini-helios/
├── main.py                   # Orquestador de la elección (modo manual y simulación)
├── parametros.py             # Generación de primos seguros (p, q), generador (g) y aritmética modular
├── claves.py                 # Generación y verificación de claves pública y privada
├── elgamal.py                # Cifrado ElGamal exponencial, suma homomórfica y descifrado
├── prueba_conocimiento_0.py  # Generación y verificación de ZKP (prueba de validez 0 o 1)
├── requirements.txt          # Dependencias del proyecto
└── README.md                 # Documentación del proyecto
```

## ⚙️ Requisitos e Instalación

### Prerrequisitos

* **Python 3.8** o superior.
* Librería **`gmpy2`** (utilizada para pruebas de primalidad rápidas y seguras).

### Instalación paso a paso

1. **Clonar el repositorio**

2. **Crear y activar un entorno virtual (recomendado):**

   * En Linux/macOS:

     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

   * En Windows:

     ```bash
     python -m venv venv
     venv\Scripts\activate
     ```

3. **Instalar dependencias:**

   ```bash
   pip install gmpy2
   ```

   *(Nota: En sistemas Linux, si `pip install gmpy2` requiere librerías del sistema, instala previamente `sudo apt-get install libgmp-dev libmpfr-dev libmpc-dev`).*

## 🚀 Uso y Reproducción

Para iniciar el sistema de votación y auditoría, ejecuta el archivo principal:

```bash
python main.py
```

### Modos de Ejecución

Al iniciar, el programa solicitará dos parámetros por consola:

1. **Modo de votación:**
   * **`1` (Votación manual):** Permite ingresar voto por voto (`0` o `1`) de forma interactiva.
   * **`2` (Simulación automática):** Genera $N$ votantes aleatorios, cifra sus votos, genera sus pruebas ZKP, verifica cada prueba antes de sumarla al tablero y contrasta el resultado descifrado contra el conteo real esperado.
2. **Cantidad de votantes ($N$):** Número entero positivo ($N \ge 1$). El sistema ajusta automáticamente el tamaño en bits del primo $p$ para garantizar que $N < q$.

### Ejemplo de Salida (Simulación)

```text
============================================================
MINI-HELIOS - ELGAMAL EXPONENCIAL
============================================================
1. Votación manual
2. Simulación automática
Seleccione el modo: 2
Cantidad de votantes: 100

p = 5306101367
q = 2653050683
g = 4
Clave pública h = 2198471029
Procesados: 10/100 | Válidos: 10 | Rechazados: 0
...
Procesados: 100/100 | Válidos: 100 | Rechazados: 0

============================================================
RESULTADO DE LA ELECCIÓN
============================================================
Votantes procesados: 100
Votos válidos:       100
Votos rechazados:    0
Votos por 0:         48
Votos por 1:         52
Porcentajes: 0 = 48.00% | 1 = 52.00%
Cifrado acumulado:   (3184920144, 1049283741)
Suma esperada (simulación): 52
Escrutinio correcto: True
```

## 🧮 Fundamento Criptográfico

1. **Cifrado del Voto ($m \in \{0, 1\}$):**
   Dado un generador $g$, clave pública $h = g^x \bmod p$ y un nonce aleatorio $r \in \mathbb{Z}_q^*$:

   $$
   (\alpha, \beta) = (g^r \bmod p,\; g^m \cdot h^r \bmod p)
   $$

2. **Prueba de Conocimiento Cero (Disyunción OR):**
   El votante demuestra conocer $r$ tal que $\log_g(\alpha) = \log_h(\beta) = r$ (caso $m=0$) **O** $\log_g(\alpha) = \log_h(\beta \cdot g^{-1}) = r$ (caso $m=1$). Se simula la rama falsa y se cierra la rama real usando el reto global $c = \text{SHA-256}(\alpha \parallel \beta \parallel a_0 \parallel b_0 \parallel a_1 \parallel b_1) \bmod q$.

3. **Escrutinio Homomórfico:**
   El producto componente a componente de todos los votos válidos produce:

   $$
   (A, B) = \left(\prod_{i=1}^N \alpha_i \bmod p,\; \prod_{i=1}^N \beta_i \bmod p\right) = \left(g^{\sum r_i} \bmod p,\; g^{\sum m_i} \cdot h^{\sum r_i} \bmod p\right)
   $$

   Al descifrar $(A, B)$ con $x$, se obtiene $g^{\sum m_i} \bmod p$, resolviendo el total $\sum m_i$ mediante búsqueda secuencial acotada por el número de votos válidos.

## ⚠️ Nota sobre Seguridad y Alcance Académico

* Por defecto, `main.py` utiliza módulos de **32 bits** (escalables dinámicamente según $N$) para agilizar las pruebas de rendimiento y demostraciones en clase. En un entorno de producción real, se requieren primos seguros de al menos **2048–3072 bits**.
* Actualmente, la clave privada $x$ es generada por una única entidad de autoridad electoral en memoria. Como trabajo futuro (extensión de umbral), $x$ puede dividirse entre múltiples administradores mediante **ElGamal de umbral (Shamir Secret Sharing)** con pruebas de descifrado parcial (Chaum-Pedersen).
