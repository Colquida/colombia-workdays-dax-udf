"""Implementación de referencia en Python que replica EXACTAMENTE la lógica DAX.
Sirve para validar reglas y calcular los valores esperados de las pruebas."""
from datetime import date, timedelta

CHIQ_DESDE, CHIQ_HASTA = 2026, 9999
PISO = 1984


def pascua(y):
    a = y % 19
    b = y // 100
    c = y % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = (h + l - 7 * m + 114) % 31 + 1
    return date(y, mes, dia)


def a_lunes(d):
    dow = d.isoweekday()  # 1 = lunes ... 7 = domingo (igual que WEEKDAY(x, 2))
    return d if dow == 1 else d + timedelta(days=8 - dow)


def festivos(y):
    p = pascua(y)
    td = timedelta
    filas = [
        (date(y, 1, 1), "Año Nuevo", "Fijo", True),
        (a_lunes(date(y, 1, 6)), "Reyes Magos", "Ley Emiliani", True),
        (a_lunes(date(y, 3, 19)), "San José", "Ley Emiliani", True),
        (p - td(3), "Jueves Santo", "Pascua", True),
        (p - td(2), "Viernes Santo", "Pascua", True),
        (date(y, 5, 1), "Día del Trabajo", "Fijo", True),
        (p + td(43), "Ascensión del Señor", "Pascua + Emiliani", True),
        (p + td(64), "Corpus Christi", "Pascua + Emiliani", True),
        (p + td(71), "Sagrado Corazón", "Pascua + Emiliani", True),
        (a_lunes(date(y, 6, 29)), "San Pedro y San Pablo", "Ley Emiliani", True),
        (a_lunes(date(y, 7, 9)), "Virgen de Chiquinquirá", "Ley Emiliani (Ley 2578 de 2026)", CHIQ_DESDE <= y <= CHIQ_HASTA),
        (date(y, 7, 20), "Día de la Independencia", "Fijo", True),
        (date(y, 8, 7), "Batalla de Boyacá", "Fijo", True),
        (a_lunes(date(y, 8, 15)), "Asunción de la Virgen", "Ley Emiliani", True),
        (a_lunes(date(y, 10, 12)), "Día de la Raza", "Ley Emiliani", True),
        (a_lunes(date(y, 11, 1)), "Todos los Santos", "Ley Emiliani", True),
        (a_lunes(date(y, 11, 11)), "Independencia de Cartagena", "Ley Emiliani", True),
        (date(y, 12, 8), "Inmaculada Concepción", "Fijo", True),
        (date(y, 12, 25), "Navidad", "Fijo", True),
    ]
    return [(f, n, r) for f, n, r, aplica in filas if aplica and y >= PISO]


def es_festivo(d):
    return d in {f for f, _, _ in festivos(d.year)}


def es_laborable(d, sab=False):
    dow = d.isoweekday()
    return dow <= 5 or (sab and dow == 6)


def es_habil(d, sab=False):
    return es_laborable(d, sab) and not es_festivo(d)


def dias_habiles_entre(i, f, sab=False):
    if f <= i:
        return 0
    return sum(1 for k in range(1, (f - i).days + 1) if es_habil(i + timedelta(k), sab))


def sumar_dias_habiles(d, n, sab=False):
    if n == 0:
        return d
    paso = 1 if n > 0 else -1
    cuenta, x = 0, d
    while cuenta < abs(n):
        x += timedelta(paso)
        if es_habil(x, sab):
            cuenta += 1
    return x
