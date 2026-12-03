# How CO.Workdays works

Versión en español: [ALGORITMOS.md](../es/ALGORITMOS.md)

This document explains how each function calculates holidays and business days. The library has no list of dates per year: it has the rules that define each holiday, and it uses them to calculate any year from 1984 onward.

Colombia's holidays come from four kinds of rule:

| Type | Rule | Examples |
|---|---|---|
| Fixed | Always the same day | January 1, July 20, December 25 |
| Emiliani Law | Fixed date, but moved to the following Monday | Epiphany (Jan 6), Saint Joseph (Mar 19), Chiquinquirá (Jul 9) |
| Easter | A fixed distance from Easter Sunday | Maundy Thursday, Good Friday |
| Easter + Emiliani | A fixed distance from Easter, already moved to Monday | Ascension, Corpus Christi, Sacred Heart |

If you can calculate Easter and move a date to Monday, you can calculate the whole calendar.

---

## 1. Easter (`CO.Easter`)

### The Church's rule

Easter Sunday is the first Sunday after the first full moon on or after March 21. That "full moon" isn't the astronomical one but an *ecclesiastical* full moon computed from tables. That's why it can be calculated with pure arithmetic, without astronomical data.

The difficulty is that it combines three cycles that don't fit together:

1. **The lunar cycle:** 19 solar years last almost exactly as long as 235 lunar months (the Metonic cycle). The Moon's phases repeat on the same dates every 19 years.
2. **The Gregorian solar calendar:** a leap year every 4 years, except century years not divisible by 400 (1900 was not a leap year; 2000 was).
3. **Days of the week:** the result has to land on a Sunday.

### The algorithm

I use the "anonymous" Gregorian algorithm, published in 1876 and popularized by Jean Meeus. It only uses integer division (`QUOTIENT`) and remainder (`MOD`). What each step represents:

| Step | Calculation | What it represents |
|---|---|---|
| `a` | `year MOD 19` | Where we are in the 19-year lunar cycle |
| `b`, `c` | `year ÷ 100`, `year MOD 100` | Splits the century from the year within the century, because calendar corrections apply per century |
| `d`, `e` | `b ÷ 4`, `b MOD 4` | Solar correction: how many century leap years have been skipped (1700, 1800, 1900...) |
| `f`, `g` | `(b + 8) ÷ 25`, `(b - f + 1) ÷ 3` | Lunar correction: the 19-year cycle isn't perfect and the Moon drifts 1 day every ~300 years. The Gregorian calendar compensates 8 times every 2,500 years |
| `h` | `(19a + b - d - g + 15) MOD 30` | Days from March 21 to the paschal full moon. Each year the Moon "shifts" 11 days (365 days of the solar year - 354 of 12 lunar months), and `19a MOD 30` is equivalent to shifting -11 days per year. It's adjusted with the solar (`b - d`) and lunar (`g`) corrections, and the `MOD 30` reflects that the tables use 30-day lunar months |
| `i`, `k` | `c ÷ 4`, `c MOD 4` | Leap years within the century, needed to know the day of the week |
| `l` | `(32 + 2e + 2i - h - k) MOD 7` | Days from the full moon to the following Sunday. Each normal year shifts the weekday by 1 and each leap year by 2; that's where the `2e`, `2i` and `k` terms come from |
| `m` | `(a + 11h + 22l) ÷ 451` | Almost always 0. It's 1 in rare cases where the ecclesiastical rules force Easter one week earlier, so it never falls after April 25. Between 1900 and 2200 this only happens in 1954, 1981, 2049, 2076, 2106 and 2133 |

The result is:

```
Easter = March 22 + h + l - 7m
```

The last two lines just turn "March 22 + x days" into a month and a day:

```
n     = h + l - 7m + 114        // 114 = 3 × 31 + 21
month = n ÷ 31                  // gives 3 (March) or 4 (April)
day   = (n MOD 31) + 1
```

The 114 trick: if `x = 0`, `n = 114`, and `114 ÷ 31 = 3` remainder 21, i.e. March 22. If `x = 10`, `n = 124`, `124 ÷ 31 = 4` remainder 0, i.e. April 1. It works because Easter always falls between March 22 and April 25, and March has 31 days.

Example with 2026: `a = 12`, `b = 20`, `c = 26`, `d = 5`, `e = 0`, `f = 1`, `g = 6`, `h = 12`, `i = 6`, `k = 2`, `l = 2`, `m = 0`, so Easter is March 22 + 14 days = April 5, 2026.

You don't need to memorize the constants. What matters is that each block corrects one of the three cycles, and that the result was validated against an independent implementation for every year from 1900 to 2200, without a single difference.

### Holidays that depend on Easter

Since Easter is always a Sunday, everything that depends on it falls on a known weekday. That's why moving to Monday can be written as a fixed number of days:

| Holiday | Original celebration | Already moved to Monday |
|---|---|---|
| Maundy Thursday | Easter - 3 (Thursday) | Not moved |
| Good Friday | Easter - 2 (Friday) | Not moved |
| Ascension | Easter + 39 (Thursday: 5 weeks + 4 days) | + 4 days = Easter + 43 |
| Corpus Christi | Easter + 60 (Thursday: 8 weeks + 4 days) | + 4 days = Easter + 64 |
| Sacred Heart | Easter + 68 (Friday: 9 weeks + 5 days) | + 3 days = Easter + 71 |

---

## 2. The Emiliani Law (`CO.MoveToMonday`)

If the date falls on a Monday, it stays. Otherwise, it moves to the following Monday.

`WEEKDAY(date, 2)` numbers the days from 1 (Monday) to 7 (Sunday). To reach the next Monday you add `8 - day`:

| Falls on | `WEEKDAY` | Add `8 - day` | Result |
|---|---|---|---|
| Monday | 1 | (doesn't move) | Same day |
| Tuesday | 2 | 6 | Following Monday |
| Wednesday | 3 | 5 | Following Monday |
| Sunday | 7 | 1 | Following Monday |

Example: November 1, 2026 is a Sunday (`WEEKDAY = 7`), so you add 1 and land on Monday, November 2.

---

## 3. Validity ranges: when the law changes (`CO.Holidays`)

Each holiday has a range of years `[ValidFrom, ValidTo]`, and for a given year only the holidays whose range contains it are included:

```
include the holiday  ⟺  ValidFrom ≤ year ≤ ValidTo
```

It's the same idea as a type 2 slowly changing dimension in data modeling: instead of overwriting the rule, you give it a start and an end, so history is never rewritten.

Example with Our Lady of Chiquinquirá (Law 2578 of 2026):

| Scenario | `ValidFrom` | `ValidTo` | 2025 | 2026 | 2027 |
|---|---|---|---|---|---|
| Today | 2026 | 9999 | n/a | Jul 13 | Jul 12 |
| The Court strikes it down from 2027 | 2026 | 2026 | n/a | Jul 13 | n/a |

The first (Spanish) version had a single start year: switching the holiday off also erased 2026, which really was a holiday. That would have broken any historical KPI, which is why it was redesigned.

The 1984 floor works the same way: the Emiliani Law applies from that year. Before it, the library returns an empty table instead of moved dates that didn't apply back then.

---

## 4. Two holidays on the same day

In some years two moved holidays coincide. June 30, 2025 was both Sacred Heart and Saints Peter and Paul. The table has 18 rows but only 17 distinct dates.

The library handles it like this:

- "Is it a holiday?" is answered with set membership (`date IN { holiday dates }`). A date appearing twice doesn't change the answer.
- The name is built with `CONCATENATEX`, sorted alphabetically, so it always comes out the same: `"Sacred Heart / Saints Peter and Paul"`.
- If you count holidays, decide whether you want rows (celebrations) or distinct dates (days off).

---

## 5. Is it a workday? (`CO.IsWorkday`)

A day is a workday if it meets two conditions:

```
IsWorkday(d)        =  IsWorkingWeekday(d)  AND  d ∉ NonWorkingDays(year of d)

IsWorkingWeekday(d) =  Monday to Friday   (or Saturday too, if saturdayIsWorkday = TRUE)
NonWorkingDays      =  National holidays  ∪  Company's custom rules
```

Consequences of this definition:

- A holiday that falls on a Saturday or Sunday doesn't remove a workday from the week. It wasn't a working day anyway.
- With `saturdayIsWorkday = TRUE`, a Saturday holiday (like May 1, 2027) is still not a workday.
- `CO.IsHoliday` only looks at the national calendar, while `CO.IsWorkday` also applies your custom rules. That way you can answer two different questions: "what does the law say?" and "is my company working that day?".

Before evaluating, each date is normalized with `DATE(YEAR(d), MONTH(d), DAY(d))`, which drops the time of day. So `2026-07-13 15:30` is recognized as a holiday.

---

## 6. Counting workdays between two dates (`CO.WorkdaysBetween`)

### What is counted: the interval `(start, end]`

It counts workdays after `start`, up to and including `end`. That's the natural way to measure "how long it took":

- You open a ticket on Monday and close it on Tuesday: it took 1 workday.
- You close it the same day: it took 0.

This convention has a very useful property, additivity:

```
Between(a, b) + Between(b, c) = Between(a, c)
```

You can split a process into stages and the sum of each stage's time equals the total time. With intervals closed on both ends you would count the cut-off day twice. This property is in the tests.

### How it's computed

1. All non-working dates for the years the interval spans are computed only once. That's the `CO.Internal.NonWorkingDates` function.
2. The list of days in the interval is generated (`CALENDAR(start + 1, end)`).
3. The days that are working weekdays and not in the non-working set are filtered and counted.

Step 1 is the key to performance. Asking "is it a holiday?" for every day would compute Easter hundreds of times. This way it's computed once per year: the cost is about 19 holidays per year plus one check per day.

---

## 7. Adding or subtracting workdays (`CO.AddWorkdays`)

### The problem

"What date is 10 workdays after December 23?" We don't know in advance how many calendar days to walk through, because it depends on the weekends and holidays along the way.

### The solution: a bounded search window

1. Open a window of `2n + 45` calendar days after the date (or before, if `n` is negative).
2. Filter the workdays in that window.
3. Take the first `n` (`TOPN(n, ..., ASC)`); the largest of them is the n-th workday (`MAXX`).

Subtracting is the mirror image: a window backwards, the `n` closest (`TOPN(n, ..., DESC)`) and the smallest of them (`MINX`).

### Why is `2n + 45` always enough?

- For large `n`: every week has at least 5 working weekdays, and holidays are under 8% of days. For `n` workdays you need about `1.5 × n` calendar days, less than `2n`.
- For small `n`: the worst case is starting right before a stretch with many holidays (Holy Week, June with several Monday holidays). The extra 45 days cover those stretches with room to spare.
- Verified: every date from 2020 to 2031 was tested with each `n` from 1 to 60, forwards and backwards (over 500,000 cases). The most demanding case needed `2n + 4` calendar days. The library uses `2n + 45`, so it has more than 40 days of margin.

### The inverse property

Adding and counting are inverse operations:

```
WorkdaysBetween( d, AddWorkdays(d, n) ) = n
```

This was verified for every date from 2025 to 2029 with several values of `n`, with no failures, and it's also in the DAX tests.

---

## 8. DAX design decisions

| Decision | Why |
|---|---|
| Table constructor `{ ( ... ), ( ... ) }` instead of `DATATABLE` | `DATATABLE` only accepts constants, and holidays are expressions (`CO.Easter(yearNumber) + 43`) |
| `VAR _year = [Value]` before calling another function | Passing an iterator column directly as an argument to another UDF raises *Cannot find name*. Capturing it in a variable fixes it |
| `CO.LibraryVersion` instead of `CO.Version` | `Version` as a name segment raised a syntax error. Names made of compound words avoid clashes with reserved words |
| `COUNTROWS(...) + 0` | `COUNTROWS` of an empty table returns BLANK, not 0 |
| `NOT ISBLANK(...)` in the SLA measures | In DAX, `BLANK <= 2` is TRUE: an open ticket would count as on time |
| Optional parameters (`saturdayIsWorkday : BOOLEAN = FALSE ()`) | The common case stays short (`CO.IsWorkday(date)`) without losing flexibility |
| `CO.` prefix and `CO.Rule.*`, `CO.Internal.*` sub-namespaces | Avoids clashes with other libraries and makes clear what can be customized and what shouldn't be touched |
| Model-independent functions | They don't depend on any table or column: they can be copied to any model and published on DAX Lib |
| Red underlines on table functions in the editor | The editor can't infer that a UDF returns a table. The engine can: if it runs and the tests pass, it's fine |

---

## 9. How it was validated

1. Reference implementation in Python, line-by-line equivalent to the DAX logic (`tools/reference_impl.py`).
2. Easter: compared with an independent library (`dateutil.easter`) over 301 years (1900-2200). Zero differences.
3. Official calendars: 2025 (including the June 30 coincidence), 2026 (19 holidays) and 2027 (19 holidays, with Mondays July 5 and 12).
4. Mathematical properties: the inverse for every date from 2025 to 2029, and additivity over 5,000 random date triples. Zero failures.
5. DAX tests (`2_CO_Workdays_tests.dax`): 40 cases with expected values that anyone can run in their own model.

Points 2 to 4, and the SLA demo figures, can be reproduced by running `python tools/validate.py` from the repository root (the Easter comparison needs `pip install python-dateutil`).
