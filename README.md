# Simulador de Cracking de Contraseñas – Password Lab

## Objetivo
Demostrar, de forma **didáctica y ética**, por qué las contraseñas débiles (cortas o predecibles) son vulnerables a un **ataque de diccionario**.  
**Solo se utilizan datos de prueba sintéticos generados por el programa.**  
Se incluyen visualizaciones con **Matplotlib** y recomendaciones automáticas.

**Solo para fines educativos. No utilizar en sistemas reales. Todos los datos son sintéticos.**

---

## Descripción

- Genera **100 contraseñas de prueba**:
  - 50 débiles (4–7 caracteres, solo minúsculas, 5 predefinidas para garantizar recuperación).
  - 50 fuertes (8–12 caracteres, mezcla de mayúsculas, minúsculas, números y símbolos).
- Las hashea con **SHA-256** y guarda los pares `usuario:hash`.
- Crea un **diccionario de prueba** con 30 palabras únicas variadas y de contexto mexicano.
- Ejecuta un **ataque de diccionario optimizado** y mide el tiempo de ejecución.
- Genera **3 gráficos** y un **CSV** con resultados.
- Ofrece **recomendaciones únicas y personalizadas** para cada contraseña recuperada, sin repetirse entre usuarios.

---

## Evolución del proyecto

El proyecto pasó por dos versiones principales:

### Versión 1 — Procedimental (`pass_Lab.py`) <- versión pasada
Código original escrito como script secuencial con funciones sueltas. Las contraseñas débiles forzadas eran las más comunes(`password`, `123456`, `qwerty`, `abc123`, `letmein`) y el diccionario era una lista de 15 palabras repetidas 10 veces. Las recomendaciones eran idénticas para todos los usuarios.

### Versión 2 — POO (`pass_Lab_POO.py`) ← versión actual
Restructuración completa en 6 clases con responsabilidad única. Se incorporaron además:
- **Contraseñas mexicanas y variadas:** ciudades, nombres con números, equipos de fútbol, fechas y jerga — igual de vulnerables pero más representativas del usuario hispanohablante real.
- **Diccionario ampliado y diversificado:** 30 palabras únicas organizadas por categorías temáticas.
- **Recomendaciones únicas por usuario:** pool de 15 consejos asignados sin repetición por ejecución.
- **Compatibilidad con Windows:** encoding UTF-8 explícito en todas las operaciones de archivo.

---

## Requisitos

```bash
Python 3.10+
pip install matplotlib
```

---

## Estructura del proyecto

```
password-lab/
├── pass_Lab_OOP.py                # Código principal — versión POO (actual)
├── pass_Lab.py                    # Código original — versión procedimental (referencia)
├── contraseñas.txt                # Contraseñas de prueba en texto plano
├── contraseñas_hash.txt           # Pares usuario:hash SHA-256
├── diccionario.txt                # Diccionario de ataque
├── resultados.txt                 # Análisis completo con recomendaciones
├── cracked_passwords.csv          # Resultados detallados (CSV)
├── cracked_passwords_bar.png      # Gráfico de barras
├── password_length_pie.png        # Gráfico circular
└── password_length_histogram.png  # Histograma de longitudes
```

---

## Arquitectura OOP

El código está organizado en **6 clases**, cada una con una responsabilidad única:

```
PasswordAudit           ← Orquestador principal (punto de entrada)
    │
    ├── PasswordGenerator     genera contraseñas sintéticas + hashes SHA-256
    ├── DictionaryGenerator   construye el diccionario de ataque
    ├── DictionaryAttack      ejecuta el ataque y mide tiempo de ejecución
    ├── ReportVisualizer      produce los 3 gráficos con Matplotlib
    └── ReportGenerator       exporta resultados a .txt y .csv con recomendaciones
```

| Clase | Responsabilidad |
|---|---|
| `PasswordGenerator` | Genera 100 contraseñas (50 débiles/mexicanas + 50 fuertes), calcula hashes SHA-256 únicos y guarda ambos archivos |
| `DictionaryGenerator` | Produce `diccionario.txt` con 30 palabras variadas: ciudades, nombres, equipos, patrones numéricos |
| `DictionaryAttack` | Lee hashes objetivo y diccionario, ejecuta el ataque por comparación de hashes y registra tiempo |
| `ReportVisualizer` | Genera los 3 gráficos; omite pie chart e histograma si no hay contraseñas recuperadas |
| `ReportGenerator` | Escribe `resultados.txt` con recomendaciones únicas por usuario y `cracked_passwords.csv` con tips rotativos |
| `PasswordAudit` | Instancia y coordina las 5 clases anteriores en el orden correcto |

### Principios de POO aplicados

**Encapsulación** — Cada clase agrupa sus datos y métodos. El estado interno solo es manipulado por la clase que lo posee.

**Métodos estáticos** — `@staticmethod` en `hash_password()` y `_hash()` cuando el cálculo no depende del estado de la instancia.

**Responsabilidad única (SRP)** — Cada clase hace exactamente una cosa. `ReportVisualizer` no conoce hashes; `DictionaryAttack` no sabe nada de CSV.

**Composición sobre herencia** — `PasswordAudit` ensambla el sistema instanciando las otras clases como componentes independientes, sin jerarquías artificiales.

**Separación de capas** — Generación → Ataque → Visualización → Reporte son capas completamente desacopladas, modificables de forma independiente.

**Atributos de clase vs. instancia** — `WEAK_PASSWORDS`, `COMMON_WORDS` y `_REC_POOL` son atributos de clase (inmutables); `self.passwords`, `self.cracked`, etc., representan el estado de cada ejecución.

---

## Implementación técnica

### Contraseñas generadas

- **Users 1–5** — contraseñas forzadas: `guadalajara`, `monterrey`, `chilango`, `chingon`, `lupita123`. Garantizan al menos 5 recuperaciones por ejecución.
- **Users 6–50** — cadenas aleatorias de 4–7 caracteres en minúsculas.
- **Users 51–100** — cadenas de 8–12 caracteres con mayúsculas, dígitos y símbolos (`!@#$%`).

La unicidad de hashes se garantiza con un `set()` que rechaza cualquier contraseña cuyo SHA-256 ya fue registrado.

### Diccionario de ataque

30 palabras únicas organizadas en categorías:

- **Ciudades y lugares:** `guadalajara`, `monterrey`, `jalisco1`, `oaxaca22`
- **Nombres propios con números:** `lupita123`, `juanito1`, `chema2024`, `azteca99`
- **Fútbol mexicano:** `america101`, `chivas2024`, `tigres7`, `pumas99`
- **Cultura y frases:** `chilango`, `chingon`, `mexico123`, `septiembre16`
- **Patrones comunes:** `qwerty123`, `abc1234`, `pass2024`, `admin123`
- **Palabras simples con números:** `sol123`, `luna456`, `noche13`, `rio777`

### Algoritmo de ataque optimizado

Pre-calcula todos los hashes del diccionario una sola vez para búsquedas O(1), en lugar de rehashear por cada par usuario-palabra:

```
1. Leer archivo de hashes → dict {usuario: hash}
2. Para cada palabra del diccionario:
   a. Calcular SHA-256(palabra)
   b. Buscar coincidencia en targets
   c. Si coincide → registrar (usuario, palabra) y eliminar de targets
3. Registrar tiempo total de ejecución
```

### Sistema de recomendaciones únicas

Un `_REC_POOL` de 15 recomendaciones y un `set` de seguimiento `used_recs` garantizan que ningún consejo se repita entre usuarios en la misma ejecución. Cada usuario recibe 2 consejos distintos, más aviso adicional si su contraseña tiene menos de 8 caracteres.

---

## Dificultades encontradas y soluciones

| # | Problema | Solución |
|---|---|---|
| 1 | `UnicodeEncodeError` en Windows con caracteres `ñ`, tildes y símbolos | `encoding="utf-8"` en todos los `open()`; CSV con `utf-8-sig` para compatibilidad con Excel |
| 2 | Contraseñas genéricas poco representativas para usuarios hispanohablantes | Nuevo set de contraseñas mexicanas: ciudades, nombres, equipos, fechas, jerga cotidiana |
| 3 | Recomendaciones idénticas para todos los usuarios sin valor diferencial | Pool de 15 recomendaciones únicas con `set` de seguimiento para evitar repeticiones |
| 4 | Posibles colisiones de hashes duplicados en la generación aleatoria | `set()` de hashes registrados; cada candidata se verifica antes de aceptarse |
| 5 | Errores `NaN` en Matplotlib al graficar listas vacías | `if not self.cracked` antes de generar pie chart e histograma |
| 6 | Acoplamiento excesivo en el código procedimental original | Migración a 6 clases con responsabilidad única y separación de capas |

---

## Resultados

El programa genera automáticamente:

| Archivo | Descripción | Condición |
|---|---|---|
| `cracked_passwords_bar.png` | Barras: contraseñas recuperadas vs. no recuperadas | Siempre |
| `password_length_pie.png` | Circular: débiles (< 8 chars) vs. fuertes (≥ 8 chars) | Solo si hay recuperadas |
| `password_length_histogram.png` | Histograma: frecuencia de longitudes crackeadas | Solo si hay recuperadas |
| `resultados.txt` | Reporte con tiempo, gráficos generados y recomendaciones únicas por usuario | Siempre |
| `cracked_passwords.csv` | Tabla: Usuario, Contraseña, Longitud, Recomendación | Siempre |

### Salida esperada en consola

```
-/ Laboratorio de seguridad de contraseñas (Integracion de POO) /-

[1/4] Generando contraseñas de prueba...
  -> Contraseñas guardadas en 'contraseñas.txt' y 'contraseñas_hash.txt'
[2/4] Generando diccionario...
  -> Diccionario guardado en 'diccionario.txt'
[3/4] Ejecutando ataque de diccionario...
      Contraseñas recuperadas: 5
      Tiempo de ejecución: 0.0028 s
[4/4] Generando visualizaciones y reportes...
  -> Grafico de barras guardado en 'cracked_passwords_bar.png'
  -> Grafico circular guardado en 'password_length_pie.png'
  -> Histograma guardado en 'password_length_histogram.png'
  -> Reporte de texto guardado en 'resultados.txt'
  -> CSV guardado en 'cracked_passwords.csv'

| Proceso completado exitosamente. |
```

---

## Tecnologías utilizadas

- **Python 3.10+**
- `hashlib` — hashing SHA-256
- `matplotlib` — visualizaciones
- `csv` — exportación de datos tabulados
- `time` — medición de tiempo de ejecución
- `random` — generación de contraseñas y selección del pool de recomendaciones
- `string` — conjuntos de caracteres para generación aleatoria

|
|
|
|
|
|
|
### Autores
+ José Roberto Aguilar Castro
+ Natalia Sofía García Vázquez
Estudiantes de 3er semestre de Ciberseguridad

## Esto empezó como una tarea de POO y terminó siendo una herramienta que demuestra, de forma visual y sencilla, por qué tus contraseñas probablemente no son tan seguras como crees.

# OBJETIVO
* Educar: Mostrar cómo las contraseñas débiles se crackean en segundos.
* Visualizar: Gráficos claros con Matplotlib.
* Accesibilidad: Colores contrastantes y descripciones para todos.
* Código limpio: 6 clases, cada una con un propósito.

# META LOGRADA
1- 100 contraseñas (50 débiles, 50 fuertes)
2- Ataque de diccionario en milisegundos
3- 3 gráficos automáticos (barras, pastel, histograma)

# Recomendaciones
-Las clases-
PasswordGenerator: Crea contraseñas y hashes
DictionaryGenerator: Arma el diccionario de ataque
DictionaryAttack: Ejecuta el ataque
ReportVisualizer: Hace los gráficos
ReportGenerator: Exporta resultados
PasswordAudit: Coordina todo
