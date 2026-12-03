# Cómo funciona CO.DiasHabiles

English version: [ALGORITHMS.md](../en/ALGORITHMS.md)

Este documento explica cómo calcula cada función los festivos y los días hábiles. La librería no tiene una lista de fechas por año: tiene las reglas con las que se definen los festivos, y con ellas calcula cualquier año desde 1984.

Los festivos de Colombia salen de cuatro tipos de regla:

| Tipo | Regla | Ejemplos |
|---|---|---|
| Fijo | Siempre el mismo día | 1 de enero, 20 de julio, 25 de diciembre |
| Ley Emiliani | Fecha fija, pero se traslada al lunes siguiente | Reyes (6 ene), San José (19 mar), Chiquinquirá (9 jul) |
| Pascua | A una distancia fija del Domingo de Pascua | Jueves y Viernes Santo |
| Pascua + Emiliani | Distancia fija de Pascua, ya trasladada a lunes | Ascensión, Corpus Christi, Sagrado Corazón |

Si sabes calcular la Pascua y trasladar al lunes, puedes calcular todo el calendario.

---

## 1. La Pascua (`CO.Pascua`)

### La regla de la Iglesia

El Domingo de Pascua es el primer domingo después de la primera luna llena que ocurre el 21 de marzo o después. Esa "luna llena" no es la astronómica, sino una luna llena *eclesiástica* calculada con tablas. Por eso es posible calcularla con aritmética pura, sin datos astronómicos.

El problema es que combina tres ciclos que no encajan entre sí:

1. **El ciclo de la Luna:** 19 años solares duran casi exactamente lo mismo que 235 meses lunares (ciclo metónico). Las fases de la Luna se repiten en las mismas fechas cada 19 años.
2. **El calendario solar gregoriano:** cada 4 años hay un bisiesto, salvo en los años de siglo no divisibles por 400 (1900 no fue bisiesto; 2000 sí).
3. **Los días de la semana:** hay que llegar a un domingo.

### El algoritmo

Uso el algoritmo gregoriano "anónimo", publicado en 1876 y popularizado por Jean Meeus. Solo usa división entera (`QUOTIENT`) y residuo (`MOD`). Lo que representa cada paso:

| Paso | Cálculo | Qué representa |
|---|---|---|
| `a` | `año MOD 19` | En qué punto del ciclo lunar de 19 años estamos |
| `b`, `c` | `año ÷ 100`, `año MOD 100` | Se separa el siglo del año dentro del siglo, porque las correcciones del calendario se aplican por siglos |
| `d`, `e` | `b ÷ 4`, `b MOD 4` | Corrección solar: cuántos bisiestos de siglo se han saltado (1700, 1800, 1900...) |
| `f`, `g` | `(b + 8) ÷ 25`, `(b - f + 1) ÷ 3` | Corrección lunar: el ciclo de 19 años no es perfecto y la Luna se adelanta 1 día cada ~300 años. El calendario gregoriano lo compensa 8 veces cada 2.500 años |
| `h` | `(19a + b - d - g + 15) MOD 30` | Días desde el 21 de marzo hasta la luna llena pascual. Cada año la Luna "se corre" 11 días (365 días del año solar - 354 de 12 lunas), y `19a MOD 30` equivale a correr -11 días por año. Se ajusta con las correcciones solar (`b - d`) y lunar (`g`), y el `MOD 30` refleja que las tablas usan meses lunares de 30 días |
| `i`, `k` | `c ÷ 4`, `c MOD 4` | Bisiestos dentro del siglo, necesarios para saber el día de la semana |
| `l` | `(32 + 2e + 2i - h - k) MOD 7` | Días desde la luna llena hasta el domingo siguiente. Cada año normal corre el día de la semana 1 posición y cada bisiesto 2; de ahí salen los términos `2e`, `2i` y `k` |
| `m` | `(a + 11h + 22l) ÷ 451` | Casi siempre vale 0. Vale 1 en casos raros en que las reglas eclesiásticas obligan a adelantar una semana, para que la Pascua nunca caiga después del 25 de abril. Entre 1900 y 2200 solo pasa en 1954, 1981, 2049, 2076, 2106 y 2133 |

El resultado es:

```
Pascua = 22 de marzo + h + l - 7m
```

Las dos últimas líneas solo convierten "22 de marzo + x días" en mes y día:

```
n   = h + l - 7m + 114        // 114 = 3 × 31 + 21
mes = n ÷ 31                  // da 3 (marzo) o 4 (abril)
día = (n MOD 31) + 1
```

El truco del 114: si `x = 0`, `n = 114`, y `114 ÷ 31 = 3` con residuo 21, o sea 22 de marzo. Si `x = 10`, `n = 124`, `124 ÷ 31 = 4` con residuo 0, o sea 1 de abril. Funciona porque la Pascua siempre cae entre el 22 de marzo y el 25 de abril, y marzo tiene 31 días.

Ejemplo con 2026: `a = 12`, `b = 20`, `c = 26`, `d = 5`, `e = 0`, `f = 1`, `g = 6`, `h = 12`, `i = 6`, `k = 2`, `l = 2`, `m = 0`, así que la Pascua es el 22 de marzo + 14 días = 5 de abril de 2026.

No necesitas memorizar las constantes. Lo importante es entender que cada bloque corrige uno de los tres ciclos, y que el resultado se validó contra una implementación independiente para todos los años entre 1900 y 2200, sin una sola diferencia.

### Los festivos que dependen de la Pascua

Como la Pascua siempre es domingo, todo lo que depende de ella cae en un día de la semana conocido. Por eso el traslado al lunes se puede escribir como un número fijo de días:

| Festivo | Celebración original | Ya trasladado a lunes |
|---|---|---|
| Jueves Santo | Pascua - 3 (jueves) | No se traslada |
| Viernes Santo | Pascua - 2 (viernes) | No se traslada |
| Ascensión | Pascua + 39 (jueves: 5 semanas + 4 días) | + 4 días = Pascua + 43 |
| Corpus Christi | Pascua + 60 (jueves: 8 semanas + 4 días) | + 4 días = Pascua + 64 |
| Sagrado Corazón | Pascua + 68 (viernes: 9 semanas + 5 días) | + 3 días = Pascua + 71 |

---

## 2. La Ley Emiliani (`CO.TrasladarALunes`)

Si la fecha cae en lunes, se queda. Si no, pasa al lunes siguiente.

`WEEKDAY(fecha, 2)` numera los días de 1 (lunes) a 7 (domingo). Para llegar al próximo lunes hay que sumar `8 - día`:

| Cae en | `WEEKDAY` | Se suma `8 - día` | Resultado |
|---|---|---|---|
| Lunes | 1 | (no se mueve) | Mismo día |
| Martes | 2 | 6 | Lunes siguiente |
| Miércoles | 3 | 5 | Lunes siguiente |
| Domingo | 7 | 1 | Lunes siguiente |

Ejemplo: el 1 de noviembre de 2026 es domingo (`WEEKDAY = 7`), así que se suma 1 y queda en el lunes 2 de noviembre.

---

## 3. Vigencias: cuando cambia la ley (`CO.Festivos`)

Cada festivo tiene un intervalo de años `[VigenteDesde, VigenteHasta]`, y para un año dado solo se incluyen los festivos cuyo intervalo lo contiene:

```
incluir el festivo  ⟺  VigenteDesde ≤ año ≤ VigenteHasta
```

Es la misma idea que una dimensión lentamente cambiante tipo 2 en modelado de datos: en lugar de sobrescribir la regla, se le pone fecha de inicio y de fin, y así la historia nunca se reescribe.

Ejemplo con la Virgen de Chiquinquirá (Ley 2578 de 2026):

| Escenario | `VigenteDesde` | `VigenteHasta` | 2025 | 2026 | 2027 |
|---|---|---|---|---|---|
| Hoy | 2026 | 9999 | no aplica | 13 jul | 12 jul |
| La Corte la tumba desde 2027 | 2026 | 2026 | no aplica | 13 jul | no aplica |

En la v1.0 había un solo año de inicio: apagar el festivo implicaba borrar también 2026, que sí fue festivo. Eso dañaba cualquier indicador histórico. Por eso se cambió.

El piso de 1984 funciona igual: la Ley Emiliani rige desde ese año. Antes, la librería devuelve una tabla vacía en lugar de fechas trasladadas que entonces no aplicaban.

---

## 4. Dos festivos el mismo día

Algunos años coinciden dos festivos trasladados. El 30 de junio de 2025 fue a la vez Sagrado Corazón y San Pedro y San Pablo. La tabla tiene 18 filas, pero solo 17 fechas distintas.

La librería lo maneja así:

- "¿Es festivo?" se resuelve con pertenencia a un conjunto (`fecha IN { fechas festivas }`). Que una fecha aparezca dos veces no cambia la respuesta.
- El nombre se arma con `CONCATENATEX`, ordenado alfabéticamente, para que siempre salga igual: `"Sagrado Corazón / San Pedro y San Pablo"`.
- Si cuentas festivos, decide si quieres filas (celebraciones) o fechas distintas (días de descanso).

---

## 5. ¿Es día hábil? (`CO.EsDiaHabil`)

Un día es hábil si cumple dos condiciones:

```
EsDiaHabil(d)  =  EsLaborable(d)  Y  d ∉ DíasNoHábiles(año de d)

EsLaborable(d) =  lunes a viernes   (o también sábado, si sabadoHabil = TRUE)
DíasNoHábiles  =  Festivos nacionales  ∪  Reglas propias de la empresa
```

Consecuencias de esta definición:

- Un festivo que cae en sábado o domingo no le quita días hábiles a la semana. Ya no era laborable.
- Con `sabadoHabil = TRUE`, un sábado festivo (como el 1 de mayo de 2027) sigue sin ser hábil.
- `CO.EsFestivo` mira solo el calendario nacional, mientras que `CO.EsDiaHabil` también aplica tus reglas propias. Así puedes responder dos preguntas distintas: "¿qué dice la ley?" y "¿trabaja mi empresa ese día?".

Antes de evaluar, cada fecha se normaliza con `DATE(YEAR(f), MONTH(f), DAY(f))`, que le quita la hora. Así, `13-jul-2026 15:30` se reconoce como festivo.

---

## 6. Contar días hábiles entre dos fechas (`CO.DiasHabilesEntre`)

### Qué se cuenta: el intervalo `(inicio, fin]`

Se cuentan los días hábiles después de `inicio`, hasta `fin` incluido. Es la forma natural de medir "cuánto tardó":

- Abres un ticket el lunes y lo cierras el martes: tardó 1 día hábil.
- Lo cierras el mismo día: tardó 0.

Esta convención tiene una propiedad muy útil, la aditividad:

```
Entre(a, b) + Entre(b, c) = Entre(a, c)
```

Puedes partir un proceso en etapas y la suma de los tiempos de cada etapa da el tiempo total. Con intervalos cerrados por ambos lados contarías dos veces el día de corte. Esta propiedad está en las pruebas.

### Cómo se calcula

1. Se calculan una sola vez todas las fechas no hábiles de los años que abarca el intervalo. Esa es la función `CO.Interno.FechasNoHabiles`.
2. Se genera la lista de días del intervalo (`CALENDAR(inicio + 1, fin)`).
3. Se filtran los que son laborables y no están en el conjunto de no hábiles, y se cuentan.

El paso 1 es la clave del rendimiento. Si se preguntara "¿es festivo?" para cada día, se calcularía la Pascua cientos de veces. Así se calcula una vez por año: el costo es de unos 19 festivos por año más un chequeo por día.

---

## 7. Sumar o restar días hábiles (`CO.SumarDiasHabiles`)

### El problema

"¿Qué fecha es 10 días hábiles después del 23 de diciembre?" No sabemos de antemano cuántos días calendario hay que recorrer, porque depende de los fines de semana y festivos que aparezcan en el camino.

### La solución: ventana de búsqueda acotada

1. Se abre una ventana de `2n + 45` días calendario después de la fecha (o antes, si `n` es negativo).
2. Se filtran los días hábiles de esa ventana.
3. Se toman los `n` primeros (`TOPN(n, ..., ASC)`) y el mayor de ellos es el n-ésimo día hábil (`MAXX`).

Para restar es el espejo: ventana hacia atrás, los `n` más cercanos (`TOPN(n, ..., DESC)`) y el menor de ellos (`MINX`).

### ¿Por qué `2n + 45` siempre alcanza?

- Para `n` grande: cada semana tiene al menos 5 días laborables, y los festivos son menos del 8 % de los días. Para `n` días hábiles se necesitan unos `1,5 × n` días calendario, menos que `2n`.
- Para `n` pequeño: lo peor es empezar justo antes de un tramo con muchos festivos (Semana Santa, junio con varios lunes festivos). Los 45 días extra cubren de sobra esos tramos.
- Comprobado: se probaron todas las fechas de 2020 a 2031 con cada `n` entre 1 y 60, hacia adelante y hacia atrás (más de 500.000 casos). El caso más exigente necesitó `2n + 4` días calendario. La librería usa `2n + 45`, así que tiene más de 40 días de margen.

### La propiedad inversa

Sumar y contar son operaciones inversas:

```
DiasHabilesEntre( f, SumarDiasHabiles(f, n) ) = n
```

Esto se verificó en todas las fechas de 2025 a 2029 con varios valores de `n`, sin fallas, y también está en las pruebas en DAX.

---

## 8. Decisiones técnicas de DAX

| Decisión | Por qué |
|---|---|
| Constructor de tabla `{ ( ... ), ( ... ) }` en lugar de `DATATABLE` | `DATATABLE` solo acepta constantes, y los festivos son expresiones (`CO.Pascua(anio) + 43`) |
| `VAR _anio = [Value]` antes de llamar a otra función | Pasar una columna de un iterador directamente como argumento a otra UDF da el error *Cannot find name*. Capturarla en una variable lo resuelve |
| `CO.VersionLibreria` en lugar de `CO.Version` | `Version` como parte del nombre dio error de sintaxis. Los nombres compuestos evitan chocar con palabras reservadas |
| `COUNTROWS(...) + 0` | `COUNTROWS` de una tabla vacía devuelve BLANK, no 0 |
| `NOT ISBLANK(...)` en las medidas de SLA | En DAX, `BLANK <= 2` es TRUE: un ticket abierto contaría como cumplido |
| Parámetros opcionales (`sabadoHabil : BOOLEAN = FALSE ()`) | El caso común queda corto (`CO.EsDiaHabil(fecha)`) sin perder flexibilidad |
| Prefijo `CO.` y subespacios `CO.Regla.*`, `CO.Interno.*` | Evita choques con otras librerías y deja claro qué se puede personalizar y qué no se debe tocar |
| Funciones independientes del modelo | No dependen de ninguna tabla ni columna: se pueden copiar a cualquier modelo y publicar en DAX Lib |
| Subrayado rojo en las funciones de tabla | El editor no puede saber que una UDF devuelve una tabla. El motor sí: si corre y las pruebas pasan, está bien |

---

## 9. Cómo se validó

1. Implementación de referencia en Python, línea por línea equivalente a la lógica DAX (`tools/reference_impl.py`).
2. Pascua: comparada con una librería independiente (`dateutil.easter`) en 301 años (1900-2200). Cero diferencias.
3. Calendarios oficiales: 2025 (incluida la coincidencia del 30 de junio), 2026 (19 festivos) y 2027 (19 festivos, con los lunes 5 y 12 de julio).
4. Propiedades matemáticas: la inversa en todas las fechas de 2025 a 2029, y la aditividad en 5.000 tríos de fechas al azar. Cero fallas.
5. Pruebas en DAX (`2_CO_DiasHabiles_pruebas.dax`): 39 casos con valor esperado, que cualquiera puede ejecutar en su propio modelo.

Los puntos 2 a 4, y las cifras de la demo del SLA, se pueden repetir con `python tools/validate.py` desde la raíz del repositorio (la comparación de la Pascua necesita `pip install python-dateutil`).
