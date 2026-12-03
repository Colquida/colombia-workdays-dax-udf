"""Python reference implementation of the DAX library.

It follows the same rules as the DAX functions, step by step, so it can be used to
cross-check them and to compute the expected values of the unit tests.
See tools/validate.py for the checks described in ALGORITHMS.md.
"""
from datetime import date, timedelta
from functools import lru_cache

# Law 2578 of 2026 (Our Lady of Chiquinquirá): years in which it applies
CHIQUINQUIRA_FROM, CHIQUINQUIRA_TO = 2026, 9999
# Law 51 of 1983 (Emiliani Law) applies from 1984
FIRST_YEAR = 1984


def easter(year):
    """Easter Sunday, anonymous Gregorian algorithm (Meeus/Jones/Butcher)."""
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return date(year, month, day)


def move_to_monday(d):
    """Emiliani Law: keep Mondays, move any other day to the following Monday."""
    dow = d.isoweekday()  # 1 = Monday ... 7 = Sunday, same as WEEKDAY(x, 2) in DAX
    return d if dow == 1 else d + timedelta(days=8 - dow)


def holidays(year):
    """List of (date, name, rule) for Colombia's national holidays in a year."""
    p = easter(year)
    td = timedelta
    rows = [
        (date(year, 1, 1), "Año Nuevo", "Fixed", True),
        (move_to_monday(date(year, 1, 6)), "Reyes Magos", "Emiliani Law", True),
        (move_to_monday(date(year, 3, 19)), "San José", "Emiliani Law", True),
        (p - td(3), "Jueves Santo", "Easter", True),
        (p - td(2), "Viernes Santo", "Easter", True),
        (date(year, 5, 1), "Día del Trabajo", "Fixed", True),
        (p + td(43), "Ascensión del Señor", "Easter + Emiliani", True),
        (p + td(64), "Corpus Christi", "Easter + Emiliani", True),
        (p + td(71), "Sagrado Corazón", "Easter + Emiliani", True),
        (move_to_monday(date(year, 6, 29)), "San Pedro y San Pablo", "Emiliani Law", True),
        (move_to_monday(date(year, 7, 9)), "Virgen de Chiquinquirá", "Emiliani Law",
         CHIQUINQUIRA_FROM <= year <= CHIQUINQUIRA_TO),
        (date(year, 7, 20), "Día de la Independencia", "Fixed", True),
        (date(year, 8, 7), "Batalla de Boyacá", "Fixed", True),
        (move_to_monday(date(year, 8, 15)), "Asunción de la Virgen", "Emiliani Law", True),
        (move_to_monday(date(year, 10, 12)), "Día de la Raza", "Emiliani Law", True),
        (move_to_monday(date(year, 11, 1)), "Todos los Santos", "Emiliani Law", True),
        (move_to_monday(date(year, 11, 11)), "Independencia de Cartagena", "Emiliani Law", True),
        (date(year, 12, 8), "Inmaculada Concepción", "Fixed", True),
        (date(year, 12, 25), "Navidad", "Fixed", True),
    ]
    return [(d, name, rule) for d, name, rule, applies in rows if applies and year >= FIRST_YEAR]


@lru_cache(maxsize=None)
def _holiday_dates(year):
    return frozenset(d for d, _, _ in holidays(year))


def is_holiday(d):
    return d in _holiday_dates(d.year)


def is_working_weekday(d, saturday_is_workday=False):
    dow = d.isoweekday()
    return dow <= 5 or (saturday_is_workday and dow == 6)


def is_workday(d, saturday_is_workday=False):
    return is_working_weekday(d, saturday_is_workday) and not is_holiday(d)


def workdays_between(start, end, saturday_is_workday=False):
    """Workdays in (start, end]: the start date is not counted, the end date is."""
    if end <= start:
        return 0
    return sum(1 for k in range(1, (end - start).days + 1)
               if is_workday(start + timedelta(k), saturday_is_workday))


def add_workdays(d, n, saturday_is_workday=False):
    """Adds n workdays (subtracts if n is negative)."""
    if n == 0:
        return d
    step = 1 if n > 0 else -1
    count, x = 0, d
    while count < abs(n):
        x += timedelta(step)
        if is_workday(x, saturday_is_workday):
            count += 1
    return x
