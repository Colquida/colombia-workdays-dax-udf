"""Reproduces the checks described in ALGORITHMS.md / ALGORITMOS.md.

Usage (from the repository root):
    python tools/validate.py

Requirements: Python 3.9+. The Easter comparison also needs python-dateutil
(pip install python-dateutil); without it, that check is skipped.
The script exits with code 1 if any check fails.
"""
import csv
import pathlib
import random
import sys
from bisect import bisect_left, bisect_right
from datetime import date, timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import reference_impl as R  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
failures = 0


def check(name, ok, detail=""):
    global failures
    failures += not ok
    print(f"[{'OK' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))


def d(s):
    return date.fromisoformat(s)


# 1. Easter against an independent implementation -----------------------------
try:
    from dateutil.easter import easter as easter_dateutil
    diffs = [y for y in range(1900, 2201) if R.easter(y) != easter_dateutil(y)]
    check("Easter matches dateutil for 1900-2200 (301 years)", not diffs, f"differences: {diffs}" if diffs else "")
except ImportError:
    print("[SKIP] Easter vs dateutil: install python-dateutil to run this check")


def m_term(y):
    a, b, c = y % 19, y // 100, y % 100
    dd, e, f = b // 4, b % 4, (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - dd - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    return (a + 11 * h + 22 * l) // 451


m_years = [y for y in range(1900, 2201) if m_term(y) == 1]
check("Years where the m correction applies (1900-2200)", m_years == [1954, 1981, 2049, 2076, 2106, 2133], str(m_years))

# 2. Published calendars --------------------------------------------------------
published = {
    2025: ["01-01", "01-06", "03-24", "04-17", "04-18", "05-01", "06-02", "06-23", "06-30",
           "07-20", "08-07", "08-18", "10-13", "11-03", "11-17", "12-08", "12-25"],
    2026: ["01-01", "01-12", "03-23", "04-02", "04-03", "05-01", "05-18", "06-08", "06-15", "06-29",
           "07-13", "07-20", "08-07", "08-17", "10-12", "11-02", "11-16", "12-08", "12-25"],
    2027: ["01-01", "01-11", "03-22", "03-25", "03-26", "05-01", "05-10", "05-31", "06-07", "07-05",
           "07-12", "07-20", "08-07", "08-16", "10-18", "11-01", "11-15", "12-08", "12-25"],
}
for year, days in published.items():
    expected = {d(f"{year}-{x}") for x in days}
    got = {x for x, _, _ in R.holidays(year)}
    check(f"{year} calendar matches the published list ({len(expected)} dates)", got == expected,
          f"missing {sorted(expected - got)}, extra {sorted(got - expected)}" if got != expected else "")
check("2025: 18 holidays on 17 distinct dates (June 30 is shared)",
      len(R.holidays(2025)) == 18 and len({x for x, _, _ in R.holidays(2025)}) == 17)
check("No holidays before the Emiliani Law (1983)", R.holidays(1983) == [])

# 3. Expected values used in the DAX unit tests ----------------------------------
values = {
    "Workdays in 2026": (R.workdays_between(date(2025, 12, 31), date(2026, 12, 31)), 242),
    "Workdays in 2026 with Saturdays": (R.workdays_between(date(2025, 12, 31), date(2026, 12, 31), True), 294),
    "Workdays in 2027": (R.workdays_between(date(2026, 12, 31), date(2027, 12, 31)), 245),
    "Workdays in 2028": (R.workdays_between(date(2027, 12, 31), date(2028, 12, 31)), 242),
    "Holy Week 2026 (Mar 27 to Apr 6)": (R.workdays_between(date(2026, 3, 27), date(2026, 4, 6)), 4),
    "2026-12-30 + 5 workdays": (R.add_workdays(date(2026, 12, 30), 5), date(2027, 1, 7)),
    "2026-07-15 - 3 workdays": (R.add_workdays(date(2026, 7, 15), -3), date(2026, 7, 9)),
}
for name, (got, exp) in values.items():
    check(f"Test value: {name} = {exp}", got == exp, f"got {got}" if got != exp else "")

# 4. Search window of AddWorkdays (2n + 45 calendar days) -------------------------
first, last = date(2019, 1, 1), date(2033, 12, 31)
all_days = [first + timedelta(k) for k in range((last - first).days + 1)]
workdays = [x for x in all_days if R.is_workday(x)]  # sorted list of every workday


def nth_workday(x, n):
    """n-th workday after x (n > 0) or before x (n < 0), looked up in the sorted list."""
    return workdays[bisect_right(workdays, x) + n - 1] if n > 0 else workdays[bisect_left(workdays, x) + n]


test_days = [x for x in all_days if date(2020, 1, 1) <= x <= date(2031, 12, 31)]
worst, cases = -10**9, 0
for x in test_days:
    for n in range(1, 61):
        worst = max(worst, (nth_workday(x, n) - x).days - 2 * n, (x - nth_workday(x, -n)).days - 2 * n)
        cases += 2
check(f"AddWorkdays window: {cases:,} cases (2020-2031, n = 1..60, both directions)", worst < 45,
      f"most demanding case needed 2n + {worst} calendar days")
sample = random.Random(7).sample(test_days, 300)
mismatch = [x for x in sample for n in (1, 10, -10) if R.add_workdays(x, n) != nth_workday(x, n)]
check("List lookup agrees with add_workdays (sample of 300 dates)", not mismatch)

# 5. Inverse and additivity -------------------------------------------------------
bad = sum(R.workdays_between(x, R.add_workdays(x, n)) != n
          for x in all_days if date(2025, 1, 1) <= x <= date(2029, 12, 31) for n in (1, 3, 7, 20))
check("Inverse: WorkdaysBetween(d, AddWorkdays(d, n)) = n for every date 2025-2029", bad == 0, f"{bad} failures" if bad else "")
rnd, bad = random.Random(1), 0
for _ in range(5000):
    a = date(2024, 1, 1) + timedelta(rnd.randint(0, 2000))
    b = a + timedelta(rnd.randint(0, 200))
    c = b + timedelta(rnd.randint(0, 200))
    bad += R.workdays_between(a, b) + R.workdays_between(b, c) != R.workdays_between(a, c)
check("Additivity on 5,000 random date triples", bad == 0, f"{bad} failures" if bad else "")

# 6. Demo SLA figures ----------------------------------------------------------------
rows = list(csv.DictReader(open(ROOT / "es" / "Tickets_demo.csv", encoding="utf-8")))
closed = [r for r in rows if r["FechaCierre"]]


def share(duration):
    ok = sum(duration(d(r["FechaApertura"]), d(r["FechaCierre"])) <= int(r["SLA_DiasHabiles"]) for r in closed)
    return ok, round(100 * ok / len(closed), 1)


def weekdays_only(a, b):
    return sum(1 for k in range(1, (b - a).days + 1) if (a + timedelta(k)).isoweekday() <= 5)


results = {"Calendar days": share(lambda a, b: (b - a).days),
           "Weekends removed only": share(weekdays_only),
           "Real business days": share(R.workdays_between)}
R.CHIQUINQUIRA_FROM = 2027  # simulate a holiday table without July 13, 2026
R._holiday_dates.cache_clear()
results["Holiday table missing 2026-07-13"] = share(R.workdays_between)
R.CHIQUINQUIRA_FROM = 2026
R._holiday_dates.cache_clear()

expected = {"Calendar days": 39.3, "Weekends removed only": 67.5,
            "Holiday table missing 2026-07-13": 78.6, "Real business days": 81.5}
check(f"Demo: {len(closed)} closed tickets out of {len(rows)}", (len(closed), len(rows)) == (557, 600))
for name, pct in expected.items():
    ok, got = results[name]
    check(f"Demo SLA, {name}: {pct}%", got == pct, f"{ok} of {len(closed)} = {got}%")

print("\nAll checks passed." if not failures else f"\n{failures} check(s) failed.")
sys.exit(1 if failures else 0)
