# Registro de cambios

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y la librería usa [versionado semántico](https://semver.org/lang/es/): MAYOR.MENOR.PARCHE.

## [1.1.0] — 2026-11-20

### Agregado
- Vigencia por festivo (`VigenteDesde`, `VigenteHasta`) en `CO.Festivos`: los cambios de ley ya no alteran años anteriores.
- `CO.Regla.DiasNoHabilesExtra`: días no hábiles propios de cada empresa o decretados (vacía por defecto).
- `CO.DiasNoHabiles` y `CO.MotivoDiaNoHabil`: festivos nacionales + reglas propias.
- `CO.VersionLibreria`.
- `functions.tmdl` para instalar desde la vista TMDL.
- Pruebas para 2027 y 2028, para la regla de 1984 y para las propiedades de inversa y aditividad (39 en total).
- Tabla calendario dinámica en el README.

### Cambiado
- `CO.EsDiaHabil`, `CO.DiasHabilesEntre` y `CO.SumarDiasHabiles` ahora respetan las reglas propias.
- Años anteriores a 1984 devuelven una tabla de festivos vacía (antes daban fechas trasladadas que no aplicaban).

### Eliminado
- `CO.Regla.ChiquinquiraDesde`: reemplazada por la vigencia por festivo. Con ella, apagar el festivo también borraba 2026.
- `CO.Interno.FechasFestivas`: reemplazada por `CO.Interno.FechasNoHabiles`.

## [1.0.0] — 2026-11-18

### Agregado
- Primera versión: Pascua, Ley Emiliani, Ley 2578 de 2026, días hábiles entre fechas, sumar/restar días hábiles, sábados opcionales y 24 pruebas.
