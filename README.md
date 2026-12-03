<p align="center">
  <img src="tools/icon.png" width="96" alt="Ícono de calendario con la bandera de Colombia">
</p>

<h1 align="center">Festivos y días hábiles de Colombia en DAX</h1>

<p align="center">
  Funciones DAX (UDF) para Power BI que <b>calculan</b> los festivos de Colombia para cualquier año desde 1984<br>
  y miden plazos en días hábiles reales. Sin tablas de festivos copiadas de Excel.
</p>

<p align="center">
  <b>Español</b> | <a href="README.en.md">English</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Power%20BI%20Desktop-junio%202026%2B-F2C811" alt="Power BI Desktop junio 2026 o posterior">
  <img src="https://img.shields.io/badge/DAX-UDF-0078D4" alt="Funciones DAX definidas por el usuario">
  <img src="https://img.shields.io/badge/versi%C3%B3n-1.1.0-2ea44f" alt="Versión 1.1.0">
  <img src="https://img.shields.io/badge/pruebas-39-2ea44f" alt="39 pruebas unitarias">
  <img src="https://img.shields.io/badge/licencia-MIT-blue" alt="Licencia MIT">
</p>

<p align="center">
  <a href="#por-qué">Por qué</a> |
  <a href="#inicio-rápido">Inicio rápido</a> |
  <a href="#funciones">Funciones</a> |
  <a href="#ejemplos">Ejemplos</a> |
  <a href="#personalizar">Personalizar</a> |
  <a href="#cómo-funciona">Cómo funciona</a>
</p>

---

## Por qué

Estaba enfrentando un reto en mi área de trabajo: cada vez que un festivo se cruzaba con un plazo, teníamos que calcular a mano en qué día hábil debía realizarse una acción. Por ejemplo, el sexto día hábil de diciembre de 2026 es el 9 de diciembre, porque el 8 es festivo. Con esta librería basta con `CO.SumarDiasHabiles ( DATE ( 2026, 11, 30 ), 6 )`.

Por otra parte, si mides SLA, tiempos de respuesta o fechas límite en días hábiles, la forma de contar los días cambia el resultado. Con los mismos 557 tickets, el porcentaje que cumple el SLA va de 39 % a 81,5 %:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/sla-es-dark.png">
  <img alt="Porcentaje de tickets que cumplen el SLA: días calendario 39,3 %, quitando solo fines de semana 67,5 %, tabla de festivos sin el 13 de julio 78,6 %, días hábiles reales 81,5 %" src="docs/img/sla-es-light.png">
</picture>

<sub>Datos sintéticos de la demo (`es/Tickets_demo.csv`): 557 tickets cerrados entre junio y agosto de 2026.</sub>

Las tablas de festivos copiadas a mano se desactualizan: el festivo de la Virgen de Chiquinquirá (13 de julio de 2026) lo creó una ley en junio de 2026. Esta librería calcula los festivos a partir de las reglas que los definen (la Pascua, la Ley Emiliani y las leyes vigentes), así que no hay que actualizar ninguna lista cada año.

Por eso decidí publicar este proyecto, para ayudar a otros desarrolladores de BI en Colombia que enfrenten el mismo reto.

## Inicio rápido

1. Abre tu modelo en Power BI Desktop (debe tener al menos una tabla; para probar, carga `es/Tickets_demo.csv`).
2. En la **vista de consultas DAX**, pega [`es/1_CO_DiasHabiles_funciones.dax`](es/1_CO_DiasHabiles_funciones.dax), ejecútalo y haz clic en **Actualizar modelo con cambios**.
3. En otra pestaña, ejecuta [`es/2_CO_DiasHabiles_pruebas.dax`](es/2_CO_DiasHabiles_pruebas.dax). Las 39 filas deben decir ✅.

Y ya puedes usarlas:

```dax
EsDiaHabil = CO.EsDiaHabil ( Calendario[Date] )

DiasHabilesResolucion = CO.DiasHabilesEntre ( Tickets[FechaApertura], Tickets[FechaCierre] )

FechaLimite = CO.SumarDiasHabiles ( Tickets[FechaApertura], 5 )
```

> [!TIP]
> Para instalarla rápido en otros modelos, abre la **vista TMDL**, pega [`es/functions.tmdl`](es/functions.tmdl) y haz clic en **Aplicar**.

> [!NOTE]
> El editor puede subrayar en rojo las funciones que devuelven tablas (`CO.Festivos`, `CO.DiasNoHabiles`) con *"Parameter is not the correct type"*. Es el editor, no un error: si la consulta corre y las pruebas pasan, el código está bien.

> [!WARNING]
> No instales la versión en español y la versión en inglés en el mismo modelo: implementan la misma lógica con nombres distintos.

## Qué incluye

- Pascua y sus festivos: Jueves y Viernes Santo, Ascensión, Corpus Christi y Sagrado Corazón.
- Ley Emiliani (Ley 51 de 1983): traslada al lunes los festivos que corresponden.
- Virgen de Chiquinquirá (Ley 2578 de 2026): 9 de julio, trasladable al lunes.
- Vigencia por festivo: si una ley crea o elimina un festivo, cambias un año y la historia se conserva.
- Reglas propias: días no hábiles de tu empresa (por ejemplo el 24 o el 31 de diciembre, o un día cívico decretado).
- Dos festivos el mismo día (como el 30 de junio de 2025) y sábados hábiles opcionales.
- 39 pruebas unitarias en DAX, validadas contra los calendarios oficiales de 2025 a 2027.

## Funciones

| Función | Qué hace | Ejemplo |
|---|---|---|
| `CO.EsDiaHabil(fecha, [sabadoHabil])` | Laborable y no festivo ni día propio | `CO.EsDiaHabil(Tabla[Fecha])` |
| `CO.DiasHabilesEntre(inicio, fin, [sabadoHabil])` | Días hábiles en `(inicio, fin]` | SLA, tiempos de respuesta |
| `CO.SumarDiasHabiles(fecha, n, [sabadoHabil])` | Suma o resta `n` días hábiles | Fecha límite de un trámite |
| `CO.EsFestivo(fecha)` | ¿Es festivo nacional? | `CO.EsFestivo(DATE(2026,7,13))` da TRUE |
| `CO.NombreFestivo(fecha)` | Nombre del festivo nacional | `"Virgen de Chiquinquirá"` |
| `CO.Festivos(anio)` | Tabla: `[Fecha]`, `[Festivo]`, `[Regla]` | `CO.Festivos(2027)` da 19 filas |
| `CO.DiasNoHabiles(anio)` | Festivos + reglas propias: `[Fecha]`, `[Motivo]`, `[Tipo]` | Para auditar tu calendario |
| `CO.MotivoDiaNoHabil(fecha)` | Motivo (festivo o regla propia) | `"Nochebuena (política interna)"` |
| `CO.Pascua(anio)` | Domingo de Pascua | `CO.Pascua(2027)` da 28-mar-2027 |
| `CO.TrasladarALunes(fecha)` | Regla Emiliani | `6-ene-2026` pasa a `12-ene-2026` |
| `CO.VersionLibreria()` | Versión instalada | `"1.1.0"` |
| `CO.Regla.DiasNoHabilesExtra(anio)` | Personalizable: días propios | Vacía por defecto |

Las funciones `CO.Interno.*` son auxiliares: no las llames directamente.

## Ejemplos

<details>
<summary><b>Tabla calendario dinámica con festivos</b></summary>

Modelado > Nueva tabla. Empieza en el año de tu primer dato y termina dos años después del actual; se recalcula en cada actualización:

```dax
Calendario =
VAR _desde = DATE ( YEAR ( MIN ( Tickets[FechaApertura] ) ), 1, 1 )
VAR _hasta = DATE ( YEAR ( TODAY () ) + 2, 12, 31 )
RETURN
    CALENDAR ( _desde, _hasta )
```

Columnas calculadas:

```dax
EsFestivo = CO.EsFestivo ( Calendario[Date] )
Festivo = CO.NombreFestivo ( Calendario[Date] )
EsDiaHabil = CO.EsDiaHabil ( Calendario[Date] )
MotivoNoHabil = CO.MotivoDiaNoHabil ( Calendario[Date] )
DiaHabilDelMes =
    IF (
        Calendario[EsDiaHabil],
        CO.DiasHabilesEntre ( EOMONTH ( Calendario[Date], -1 ), Calendario[Date] )
    )
```

`DiaHabilDelMes` sirve para filtrar cosas como "el 3.er día hábil del mes" (cierres contables, nómina, reportes regulatorios).

</details>

<details>
<summary><b>SLA en días hábiles (la demo de la gráfica)</b></summary>

Columnas calculadas en `Tickets` (con `es/Tickets_demo.csv`):

```dax
DiasHabilesResolucion = CO.DiasHabilesEntre ( Tickets[FechaApertura], Tickets[FechaCierre] )

FechaLimiteSLA = CO.SumarDiasHabiles ( Tickets[FechaApertura], Tickets[SLA_DiasHabiles] )

CumpleSLA =
    IF (
        NOT ISBLANK ( Tickets[FechaCierre] ),
        Tickets[DiasHabilesResolucion] <= Tickets[SLA_DiasHabiles]
    )

// Solo para comparar en la demo
DiasCalendario =
    IF (
        NOT ISBLANK ( Tickets[FechaCierre] ),
        DATEDIFF ( Tickets[FechaApertura], Tickets[FechaCierre], DAY )
    )

DiasSinFindes =
    IF (
        NOT ISBLANK ( Tickets[FechaCierre] ),
        NETWORKDAYS ( Tickets[FechaApertura] + 1, Tickets[FechaCierre] )
    )
```

Medidas:

```dax
Tickets cerrados = CALCULATE ( COUNTROWS ( Tickets ), NOT ISBLANK ( Tickets[FechaCierre] ) )

% SLA días hábiles =
    DIVIDE ( CALCULATE ( COUNTROWS ( Tickets ), Tickets[CumpleSLA] = TRUE () ), [Tickets cerrados] )

% SLA días calendario =
    DIVIDE (
        COUNTROWS (
            FILTER (
                Tickets,
                NOT ISBLANK ( Tickets[FechaCierre] )   // ojo: en DAX, BLANK <= 2 da TRUE
                    && Tickets[DiasCalendario] <= Tickets[SLA_DiasHabiles]
            )
        ),
        [Tickets cerrados]
    )

% SLA sin fines de semana =
    DIVIDE (
        COUNTROWS (
            FILTER (
                Tickets,
                NOT ISBLANK ( Tickets[FechaCierre] )
                    && Tickets[DiasSinFindes] <= Tickets[SLA_DiasHabiles]
            )
        ),
        [Tickets cerrados]
    )
```

| Forma de contar | % que cumple el SLA |
|---|---|
| Días calendario | 39,3 % |
| Solo quitando fines de semana | 67,5 % |
| Tabla de festivos sin el 13-jul-2026 | 78,6 % |
| **Días hábiles reales (CO.DiasHabiles)** | **81,5 %** |

Truco para la demo: cambia el `2026` de Chiquinquirá (`VigenteDesde`) por `2027`, actualiza el modelo y verás cómo caen los indicadores cuando "se te olvida" el festivo del 13 de julio. Luego déjalo como estaba.

</details>

<details>
<summary><b>Medidas para tu propio reporte</b></summary>

| Pregunta | Dónde va | Cuándo se calcula |
|---|---|---|
| ¿Este día es hábil? ¿Qué festivo es? | Columna en el calendario | Una vez, al actualizar |
| ¿Cuántos días hábiles tardó esta fila? ¿Cuál es su fecha límite? | Columna en tu tabla de hechos | Una vez, al actualizar |
| ¿Cuántos días hábiles tiene lo que estoy filtrando? ¿Cómo va el mes? | Medida | Cada vez que se filtra un visual |

```dax
Días hábiles = CALCULATE ( COUNTROWS ( Calendario ), Calendario[EsDiaHabil] = TRUE () )

Ventas por día hábil = DIVIDE ( [Ventas], [Días hábiles] )

Días hábiles del mes = CO.DiasHabilesEntre ( EOMONTH ( TODAY (), -1 ), EOMONTH ( TODAY (), 0 ) )

Días hábiles transcurridos = CO.DiasHabilesEntre ( EOMONTH ( TODAY (), -1 ), TODAY () )

Proyección cierre de mes =
    DIVIDE (
        CALCULATE ( [Ventas], DATESBETWEEN ( Calendario[Date], EOMONTH ( TODAY (), -1 ) + 1, TODAY () ) ),
        [Días hábiles transcurridos]
    ) * [Días hábiles del mes]
```

Rendimiento: las funciones calculan los festivos al vuelo, así que son portables. Para tablas de hechos muy grandes, materializa `EsDiaHabil` en tu tabla calendario y cuenta con `CALCULATE` sobre el calendario.

</details>

## Personalizar

Días no hábiles propios. Edita solo `CO.Regla.DiasNoHabilesExtra`. Cada fila es `( Fecha, Motivo, ¿Aplica? )`:

```dax
( DATE ( anio, 1, 1 ), "(plantilla vacía)", FALSE () )
, ( DATE ( anio, 12, 24 ), "Nochebuena (política interna)", TRUE () )   // todos los años
, ( DATE ( 2027, 3, 15 ), "Día cívico decretado", anio = 2027 )          // solo 2027
```

Estos días cuentan como no hábiles en `CO.EsDiaHabil`, `CO.DiasHabilesEntre` y `CO.SumarDiasHabiles`, pero no en `CO.EsFestivo`, que sigue siendo solo el calendario nacional.

Si cambia la ley. Cada festivo en `CO.Festivos` tiene `VigenteDesde` y `VigenteHasta`. Si la Corte Constitucional tumba la Ley 2578 con efecto desde 2027, cambias el `9999` de Chiquinquirá por `2026`: el 13 de julio de 2026 se conserva como festivo y desaparece desde 2027.

Separar el núcleo (`CO.*`) de tus reglas (`CO.Regla.*`) te permite actualizar sin perder tus ajustes: guarda una copia de tu `CO.Regla.DiasNoHabilesExtra` y vuelve a pegarla después de actualizar.

<details>
<summary>¿Vienes de la v1.0?</summary>

Actualizar no borra funciones viejas. Elimina a mano `CO.Regla.ChiquinquiraDesde` y `CO.Interno.FechasFestivas` en el Explorador de modelos > Funciones.

</details>

## Cómo funciona

La explicación completa está en [es/ALGORITMOS.md](es/ALGORITMOS.md): el cálculo de la Pascua paso a paso, la Ley Emiliani, las vigencias, el conteo y la suma de días hábiles, y cómo se validó. Esas comprobaciones se pueden repetir con `python tools/validate.py`.

<details>
<summary>Estructura del repositorio</summary>

```
es/        Versión en español: funciones, pruebas, instalador TMDL, algoritmos, datos de ejemplo
en/        Versión en inglés (mismos archivos, nombres en inglés)
daxlib/    Paquete para DAX Lib, generado a partir de la versión en inglés
docs/      Imágenes del README
tools/     Generadores, implementación de referencia en Python y validate.py
```

`tools/build_tmdl.py` genera los `functions.tmdl` a partir de los archivos `.dax`, y `tools/build_daxlib.py` genera el paquete de DAX Lib. Edita siempre los `.dax` y vuelve a generar. Si guardas tu reporte como proyecto de Power BI (`.pbip`), las funciones quedan en `definition/functions.tmdl`, listas para control de versiones.

</details>

## Próximamente en DAX Lib

La versión en inglés se publicará en [DAX Lib](https://daxlib.org) como el paquete `Colquida.Holidays.Colombia`, con las mismas funciones bajo ese prefijo (por ejemplo, `Colquida.Holidays.Colombia.IsWorkday`).

## Aviso legal

> [!IMPORTANT]
> Esta librería implementa la legislación vigente a noviembre de 2026. No es asesoría legal: ante decretos o fallos nuevos, verifica con las fuentes oficiales y revisa el [CHANGELOG](es/CHANGELOG.md).

Fuentes: Ley 51 de 1983 (Ley Emiliani), traslado de festivos al lunes; Ley 2578 de 2026, artículo 6, Día de Nuestra Señora del Rosario de Chiquinquirá (9 de julio) como festivo nacional, con traslado según la Ley 51 de 1983.

## Autor

Jonathan Torres Benítez ([@Colquida](https://github.com/Colquida))

Si encuentras un error o quieres adaptarla a otro país, abre un *issue*.

## Licencia

[MIT](LICENSE).
