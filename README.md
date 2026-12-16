# 🗳️ Mini-Helios: Protocolo de Voto Electrónico Verificable

### Universidad Nacional de Colombia Sede Medellín
#### Criptografía y seguridad
##### Integrantes:
- Dylan Stiv López
- Juan David Ruiz
- Luisa Rendón

---

Implementación completa en Python y Web de una versión simplificada del protocolo de voto electrónico **Helios** (**Variante B**). Este proyecto demuestra cómo combinar **cifrado homomórfico aditivo (ElGamal exponencial distribuido)**, **pruebas de conocimiento cero no interactivas (ZKP disyuntiva con heurística Fiat-Shamir)** y **pruebas de descifrado parcial (Chaum-Pedersen)** para garantizar el secreto del voto, la distribución de confianza entre múltiples administradores y la verificabilidad universal del escrutinio.

---

## 📋 Características Principales

* **Parámetros Criptográficos y Aritmética Modular (`parametros.py`):** Generación de primos seguros ($p = 2q + 1$) y del subgrupo cíclico $G$ de orden primo $q$ con generador $g$ (incluye soporte para el grupo estándar **RFC 3526 de 2048 bits** en producción web).
* **Gestión y Validación de Claves (`claves.py`):** Generación de pares $(x_i, h_i = g^{x_i} \bmod p)$ y verificación matemática de pertenencia al subgrupo.
* **Cifrado Homomórfico ElGamal Exponencial (`elgamal.py`):** Cifrado de votos binarios $m \in \{0, 1\}$, suma homomórfica mediante multiplicación componente a componente de boletas y recuperación del escrutinio por búsqueda acotada del logaritmo discreto.
* **Pruebas de Conocimiento Cero de Validez (`prueba_conocimiento_0.py`):** Protocolo $\Sigma$ disyuntivo (prueba OR) con **Fiat-Shamir (SHA-256)** que demuestra que cada voto cifrado corresponde estrictamente a $0$ o $1$ sin revelar la elección.
* **Escrutinio Distribuido y Verificador Independiente (`escrutinio.py`):**
  * **Clave Pública Conjunta:** Combinación multiplicativa $H = \prod h_i \bmod p$ entre $k$ administradores.
  * **Descifrado Parcial Verificable:** Cada administrador aporta $d_i = A^{x_i} \bmod p$ acompañado de una prueba ZKP de **Chaum-Pedersen** ($\log_g(h_i) = \log_A(d_i)$).
  * **Auditoría Externa:** Cualquier observador independiente puede descargar el tablero público y verificar matemáticamente todas las boletas, descifrados parciales y el conteo final.
* **Aplicación Web Full-Stack (`index.html`, `api/index.py`, `supabase.sql`):**
  * Cifrado y generación de pruebas ZKP directamente en el navegador del cliente (sin enviar el voto en claro ni la clave privada del administrador al servidor).
  * Backend serverless en **Vercel** y base de datos **Supabase (PostgreSQL)** protegida con políticas *Row Level Security (RLS)* y rastreadores públicos (*ballot trackers*) por votante.
* **Simulación, Pruebas de Estrés y Detección de Fraude (`main.py`, `urna_virtual.py`, `generar_votos.py`, `prueba_votos.py`):** Herramientas de consola para pruebas masivas (ej. 10,000 votantes con 512 bits), inyección de votos inválidos y simulación de manipulación de urna por un administrador malicioso.

---

## 🏗️ Arquitectura del Proyecto

```text
proyecto-votacion-helios/
├── api/
│   └── index.py              # API REST serverless (Vercel) para gestión de fases, urna y tablero
├── index.html                # Interfaz web (docente, administradores, votantes y auditoría)
├── escrutinio.py             # Lógica de múltiples administradores, Chaum-Pedersen (2048 bits) y verificador CLI
├── main.py                   # Simulador interactivo por consola (modo manual y automático)
├── urna_virtual.py           # Funciones de acumulación de boletas, descifrado y auditoría local
├── generar_votos.py          # Generador de dataset de prueba (votos.txt) con inyección de fraudes
├── prueba_votos.py           # Benchmark de rendimiento (10,000 votos, 512 bits) y prueba de ataque
├── parametros.py             # Generación de primos seguros (p, q), generador (g) y aritmética modular
├── claves.py                 # Generación y verificación de claves pública y privada
├── elgamal.py                # Cifrado ElGamal exponencial, suma homomórfica y descifrado
├── prueba_conocimiento_0.py  # Generación y verificación de ZKP (prueba de validez 0 o 1)
├── supabase.sql              # Esquema de tablas y políticas RLS para Supabase
├── vercel.json               # Configuración de funciones serverless en Vercel
├── requirements.txt          # Dependencias de Python (gmpy2)
└── README.md                 # Documentación del proyecto
```

---

## ⚙️ Requisitos e Instalación Local

### Prerrequisitos
* **Python 3.8** o superior.
* Librería **`gmpy2`** (utilizada para pruebas de primalidad rápidas en la generación local de parámetros).

### Instalación paso a paso

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/LuBlau/proyecto-votacion-helios.git
   cd proyecto-votacion-helios
   ```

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
   pip install -r requirements.txt
   ```
   *(Nota: En sistemas Linux, si la compilación de `gmpy2` requiere cabeceras del sistema, instala previamente `sudo apt-get install libgmp-dev libmpfr-dev libmpc-dev`).*

---

## 🚀 Uso y Reproducción

El proyecto puede ejecutarse tanto en **entorno local por consola** (para pruebas de rendimiento, simulación y auditoría) como en su **versión web distribuida**.

### 1. Simulación Interactiva por Consola (`main.py`)
Permite ejecutar una elección completa en modo manual (ingresando votos `0` o `1` uno a uno) o en modo automático para $N$ votantes:
```bash
python main.py
```

### 2. Prueba de Estrés, Inyección de Fraude y Ataque (`prueba_votos.py`)
Ejecuta un escenario de **10,000 votantes con primos seguros de 512 bits**, inyectando 50 votos fraudulentos (`2`, `3`, `5`, `10`) mediante `generar_votos.py` para comprobar el rechazo automático de las ZKP, mide los tiempos de cada fase criptográfica y finalmente simula un **ataque de integridad** modificando una boleta en la urna para verificar su detección en la auditoría:
```bash
python prueba_votos.py
```

### 3. Verificador Independiente contra el Tablero Público (`escrutinio.py`)
Cualquier auditor externo puede descargar el tablero público publicado por la aplicación web y recalcular de forma independiente la validez de cada ZKP, las pruebas de Chaum-Pedersen de los administradores y el resultado final:
```bash
python escrutinio.py https://<TU-DESPLIEGUE>.vercel.app
```

---

## 🌐 Despliegue de la Aplicación Web (Vercel + Supabase)

La aplicación web permite realizar una elección real en vivo con múltiples dispositivos (Docente/Organizador, Administradores de claves y Votantes) operando con un **primo seguro de 2048 bits (RFC 3526, Grupo 14)**.

### Flujo de la Elección Web
1. **Fase de Registro (`registro`):** El docente crea la elección (pregunta y opciones `0` y `1`). Cada administrador genera su clave en su propio navegador y publica únicamente su clave pública $h_i$ (conservando $x_i$ localmente).
2. **Fase de Votación (`abierta`):** El sistema combina las claves públicas ($H = \prod h_i \bmod p$). Cada votante cifra su voto y genera la prueba ZKP en su dispositivo, recibiendo un **código rastreador** (`SHA-256` truncado) para auditar su boleta en el tablero público.
3. **Fase de Cierre y Escrutinio (`cerrada`):** Cerrada la urna, cada administrador calcula su descifrado parcial $d_i = A^{x_i} \bmod p$ junto con su prueba de **Chaum-Pedersen**. Cuando todos los administradores han aportado su parte válida, el sistema combina los parciales y publica el resultado verificado.

### Configuración de Infraestructura
1. **Base de datos (Supabase):**
   * Crea un proyecto en [Supabase](https://supabase.com/) y ejecuta el script `supabase.sql` en el *SQL Editor* para crear las tablas (`eleccion`, `admins`, `votos`) y habilitar las políticas *Row Level Security (RLS)* vinculadas al hash SHA-256 de `APP_SECRET`.
2. **Variables de Entorno (Vercel):**
   Configura las siguientes variables de entorno en tu proyecto de Vercel:
   * `SUPABASE_URL`: URL de tu proyecto Supabase.
   * `SUPABASE_KEY`: Clave pública (`anon` key) de Supabase.
   * `APP_SECRET`: Secreto compartido entre el backend de Vercel y las políticas RLS de Supabase.
   * `CLAVE_DOCENTE`: Contraseña para crear elecciones y avanzar entre fases (`registro` $\rightarrow$ `abierta` $\rightarrow$ `cerrada`).
   * `CODIGO_ADMIN`: Código de autorización para registrar administradores de claves y enviar descifrados parciales.

---

## 🧮 Fundamento Criptográfico

1. **Clave Pública Conjunta ($k$ Administradores):**
   Cada administrador $j \in \{1, \dots, k\}$ genera $x_j \in \mathbb{Z}_q^*$ y publica $h_j = g^{x_j} \bmod p$. La clave pública de la elección es:
   $$H = \prod_{j=1}^k h_j = g^{\sum_{j=1}^k x_j} \bmod p$$

2. **Cifrado del Voto ($m \in \{0, 1\}$) y Prueba Disyuntiva OR:**
   Con un nonce aleatorio $r \in \mathbb{Z}_q^*$, la boleta cifrada es:
   $$(\alpha, \beta) = (g^r \bmod p,\; g^m \cdot H^r \bmod p)$$
   El votante adjunta una ZKP no interactiva (Fiat-Shamir con SHA-256) demostrando que $\log_g(\alpha) = \log_H(\beta)$ ($m=0$) **O** $\log_g(\alpha) = \log_H(\beta \cdot g^{-1})$ ($m=1$).

3. **Suma Homomórfica y Descifrado Distribuido (Chaum-Pedersen):**
   La urna acumulada de $N$ boletas válidas es:
   $$(A, B) = \left(\prod_{i=1}^N \alpha_i \bmod p,\; \prod_{i=1}^N \beta_i \bmod p\right) = \left(g^{\sum r_i} \bmod p,\; g^{\sum m_i} \cdot H^{\sum r_i} \bmod p\right)$$
   Cada administrador publica $d_j = A^{x_j} \bmod p$ junto con una prueba de Chaum-Pedersen de igualdad de logaritmos discretos ($\log_g(h_j) = \log_A(d_j)$). Finalmente, se recupera el conteo exponencial:
   $$g^{\sum m_i} = B \cdot \left(\prod_{j=1}^k d_j\right)^{-1} \bmod p$$
   resolviendo el total de votos por la opción `1` ($\sum m_i$) mediante búsqueda secuencial acotada por $N$.

   ## Simulador Electoral, Auditoría Pública y Pruebas de Carga (Valor Agregado)

Este módulo complementa el prototipo base de **Mini-Helios** incorporando una simulación completa de elección a **512 bits**, filtrado automatizado de boletas fraudulentas y un **auditor independiente** que verifica la integridad pública de la urna sin acceder a la clave privada.

### Estructura de archivos

* **`parametros.py` y `claves.py`**: Generación de primos seguros ($p = 2q + 1$), subgrupo de orden $q$, operaciones modulares y par de claves $(x, h)$.
* **`elgamal.py`**: Cifrado ElGamal exponencial $(\alpha, \beta) = (g^r, g^m \cdot h^r)$ y descifrado de la máscara.
* **`prueba_conocimiento_0.py`**: Protocolo $\Sigma$ de Chaum-Pedersen con prueba OR y heurística de Fiat-Shamir (SHA-256) para demostrar que $m \in \{0, 1\}$.
* **`urna_virtual.py`**: Suma homomórfica de boletas, recuperación del escrutinio por logaritmo discreto acotado y **auditoría pública independiente** (`auditar_eleccion`).
* **`generar_votos.py` y `votos.txt`**: Generador de datos de entrada con distribución realista e inyección aleatoria de votos inválidos ($m \notin \{0, 1\}$).
* **`prueba_votos.py`**: Script principal que ejecuta todo el flujo electoral, mide los tiempos de cómputo por etapa (`time.perf_counter`) y simula un ataque de alteración sobre la urna tras el cierre.

### Requisitos y ejecución

1. Instalar la librería de aritmética de precisión múltiple:
   ```bash
   pip install gmpy2
   ```
2. Asegurarse de que todos los archivos `.py` estén en la misma carpeta (sin sufijos como `_2`) y ejecutar el flujo completo:
   ```bash
   python prueba_votos.py
   ```
3. *(Opcional)* Para probar distintas escalas (`100`, `1.000` o `10.000` votantes), modifica los parámetros de `generar_votos_txt(...)` dentro de `prueba_votos.py`.
