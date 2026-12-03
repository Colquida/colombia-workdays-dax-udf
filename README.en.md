<p align="center">
  <img src="tools/icon.png" width="96" alt="Calendar icon with the flag of Colombia">
</p>

<h1 align="center">Colombian holidays and business days in DAX</h1>

<p align="center">
  DAX user-defined functions (UDFs) for Power BI that <b>calculate</b> Colombia's holidays for any year from 1984 onward<br>
  and measure deadlines in real business days. No hand-copied Excel holiday tables.
</p>

<p align="center">
  <a href="README.md">Español</a> | <b>English</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Power%20BI%20Desktop-June%202026%2B-F2C811" alt="Power BI Desktop June 2026 or later">
  <img src="https://img.shields.io/badge/DAX-UDF-0078D4" alt="DAX user-defined functions">
  <img src="https://img.shields.io/badge/version-1.1.0-2ea44f" alt="Version 1.1.0">
  <img src="https://img.shields.io/badge/tests-40-2ea44f" alt="40 unit tests">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
</p>

<p align="center">
  <a href="#why">Why</a> |
  <a href="#quick-start">Quick start</a> |
  <a href="#functions">Functions</a> |
  <a href="#examples">Examples</a> |
  <a href="#customize">Customize</a> |
  <a href="#how-it-works">How it works</a>
</p>

---

## Why

I was facing a challenge in my area at work: whenever a holiday overlapped a deadline, we had to work out by hand on which business day an action should take place. For example, the sixth business day of December 2026 is December 9, because December 8 is a holiday. With this library, that is just `CO.AddWorkdays ( DATE ( 2026, 11, 30 ), 6 )`.

Beyond that, if you measure SLAs, response times or deadlines in business days, the way you count days changes the result. With the same 557 tickets, the share that meets the SLA ranges from 39% to 81.5%:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/sla-en-dark.png">
  <img alt="Share of tickets meeting the SLA: calendar days 39.3%, weekends removed only 67.5%, holiday table missing July 13 78.6%, real business days 81.5%" src="docs/img/sla-en-light.png">
</picture>

<sub>Synthetic demo data (`en/Tickets_demo.csv`): 557 tickets closed between June and August 2026.</sub>

Hand-copied holiday tables go stale: the Our Lady of Chiquinquirá holiday (July 13, 2026) was created by a law passed in June 2026. This library calculates holidays from the rules that define them (Easter, the Emiliani Law and the laws in force), so there is no list to update every year.

That's why I decided to publish this project: to help other BI developers working with Colombian business calendars who face the same challenge.

## Quick start

1. Open your model in Power BI Desktop (it needs at least one table; to try it out, load `en/Tickets_demo.csv`).
2. In **DAX query view**, paste [`en/1_CO_Workdays_functions.dax`](en/1_CO_Workdays_functions.dax), run it and click **Update model with changes**.
3. In a new tab, run [`en/2_CO_Workdays_tests.dax`](en/2_CO_Workdays_tests.dax). All 40 rows must show ✅.

Then you can use them:

```dax
IsWorkday = CO.IsWorkday ( 'Calendar'[Date] )

WorkdaysToResolve = CO.WorkdaysBetween ( Tickets[OpenDate], Tickets[CloseDate] )

Deadline = CO.AddWorkdays ( Tickets[OpenDate], 5 )
```

> [!TIP]
> To install it quickly in other models, open **TMDL view**, paste [`en/functions.tmdl`](en/functions.tmdl) and click **Apply**.

> [!NOTE]
> The editor may underline the functions that return tables (`CO.Holidays`, `CO.NonWorkingDays`) in red with *"Parameter is not the correct type"*. That's the editor, not an error: if the query runs and the tests pass, the code is fine.

> [!WARNING]
> Don't install the English and Spanish versions in the same model: they implement the same logic with different names.

## What's included

- Easter and its holidays: Maundy Thursday, Good Friday, Ascension, Corpus Christi and Sacred Heart.
- Emiliani Law (Law 51 of 1983): moves the relevant holidays to the following Monday.
- Our Lady of Chiquinquirá (Law 2578 of 2026): July 9, moved to Monday.
- Validity per holiday: if a law creates or removes a holiday, you change one year and history is preserved.
- Custom rules: your company's own non-working days (for example Dec 24 or 31, or a decreed civic day).
- Two holidays on the same day (like June 30, 2025) and optional Saturday workdays.
- Holiday names in English plus the official Spanish name.
- 40 unit tests in DAX, checked against the official 2025-2027 calendars.

## Functions

| Function | What it does | Example |
|---|---|---|
| `CO.IsWorkday(inputDate, [saturdayIsWorkday])` | Weekday that is neither a holiday nor a custom day | `CO.IsWorkday(Table[Date])` |
| `CO.WorkdaysBetween(startDate, endDate, [saturdayIsWorkday])` | Workdays in `(start, end]` | SLAs, response times |
| `CO.AddWorkdays(inputDate, workdays, [saturdayIsWorkday])` | Adds or subtracts workdays | Deadline of a process |
| `CO.IsHoliday(inputDate)` | Is it a national holiday? | `CO.IsHoliday(DATE(2026,7,13))` returns TRUE |
| `CO.HolidayName(inputDate)` | Name of the national holiday | `"Our Lady of Chiquinquirá"` |
| `CO.Holidays(yearNumber)` | Table: `[Date]`, `[Holiday]`, `[LocalName]`, `[Rule]` | `CO.Holidays(2027)` returns 19 rows |
| `CO.NonWorkingDays(yearNumber)` | Holidays + custom rules: `[Date]`, `[Reason]`, `[Type]` | To audit your calendar |
| `CO.NonWorkingReason(inputDate)` | Reason (holiday or custom rule) | `"Christmas Eve (company policy)"` |
| `CO.Easter(yearNumber)` | Easter Sunday | `CO.Easter(2027)` returns 2027-03-28 |
| `CO.MoveToMonday(inputDate)` | Emiliani rule | `2026-01-06` becomes `2026-01-12` |
| `CO.LibraryVersion()` | Installed version | `"1.1.0"` |
| `CO.Rule.ExtraNonWorkingDays(yearNumber)` | Customizable: your own days | Empty by default |

`CO.Internal.*` functions are helpers: don't call them directly.

## Examples

<details>
<summary><b>Dynamic calendar table with holidays</b></summary>

Modeling > New table. It starts in the year of your first record and ends two years after the current one; it recalculates on every refresh:

```dax
Calendar =
VAR _from = DATE ( YEAR ( MIN ( Tickets[OpenDate] ) ), 1, 1 )
VAR _to = DATE ( YEAR ( TODAY () ) + 2, 12, 31 )
RETURN
    CALENDAR ( _from, _to )
```

Calculated columns:

```dax
IsHoliday = CO.IsHoliday ( 'Calendar'[Date] )
Holiday = CO.HolidayName ( 'Calendar'[Date] )
IsWorkday = CO.IsWorkday ( 'Calendar'[Date] )
NonWorkingReason = CO.NonWorkingReason ( 'Calendar'[Date] )
WorkdayOfMonth =
    IF (
        'Calendar'[IsWorkday],
        CO.WorkdaysBetween ( EOMONTH ( 'Calendar'[Date], -1 ), 'Calendar'[Date] )
    )
```

`WorkdayOfMonth` lets you filter things like "the 3rd business day of the month" (accounting close, payroll, regulatory reports).

</details>

<details>
<summary><b>SLA in business days (the demo behind the chart)</b></summary>

Calculated columns in `Tickets` (with `en/Tickets_demo.csv`):

```dax
WorkdaysToResolve = CO.WorkdaysBetween ( Tickets[OpenDate], Tickets[CloseDate] )

SLADeadline = CO.AddWorkdays ( Tickets[OpenDate], Tickets[SLA_Workdays] )

MeetsSLA =
    IF (
        NOT ISBLANK ( Tickets[CloseDate] ),
        Tickets[WorkdaysToResolve] <= Tickets[SLA_Workdays]
    )

// For comparison in the demo only
CalendarDays =
    IF (
        NOT ISBLANK ( Tickets[CloseDate] ),
        DATEDIFF ( Tickets[OpenDate], Tickets[CloseDate], DAY )
    )

WeekdaysOnly =
    IF (
        NOT ISBLANK ( Tickets[CloseDate] ),
        NETWORKDAYS ( Tickets[OpenDate] + 1, Tickets[CloseDate] )
    )
```

Measures:

```dax
Closed tickets = CALCULATE ( COUNTROWS ( Tickets ), NOT ISBLANK ( Tickets[CloseDate] ) )

% SLA workdays =
    DIVIDE ( CALCULATE ( COUNTROWS ( Tickets ), Tickets[MeetsSLA] = TRUE () ), [Closed tickets] )

% SLA calendar days =
    DIVIDE (
        COUNTROWS (
            FILTER (
                Tickets,
                NOT ISBLANK ( Tickets[CloseDate] )   // careful: in DAX, BLANK <= 2 is TRUE
                    && Tickets[CalendarDays] <= Tickets[SLA_Workdays]
            )
        ),
        [Closed tickets]
    )

% SLA weekdays only =
    DIVIDE (
        COUNTROWS (
            FILTER (
                Tickets,
                NOT ISBLANK ( Tickets[CloseDate] )
                    && Tickets[WeekdaysOnly] <= Tickets[SLA_Workdays]
            )
        ),
        [Closed tickets]
    )
```

| How days are counted | % meeting the SLA |
|---|---|
| Calendar days | 39.3% |
| Weekends removed only | 67.5% |
| Holiday table missing 2026-07-13 | 78.6% |
| **Real business days (CO.Workdays)** | **81.5%** |

Demo trick: change Chiquinquirá's `2026` (`ValidFrom`) to `2027`, update the model and watch the KPIs drop when you "forget" the July 13 holiday. Then change it back.

</details>

<details>
<summary><b>Measures for your own report</b></summary>

| Question | Where it goes | When it's computed |
|---|---|---|
| Is this day a workday? Which holiday is it? | Column in the calendar | Once, on refresh |
| How many workdays did this row take? What's its deadline? | Column in your fact table | Once, on refresh |
| How many workdays are in what I'm filtering? How's the month going? | Measure | Every time a visual is filtered |

```dax
Workdays = CALCULATE ( COUNTROWS ( 'Calendar' ), 'Calendar'[IsWorkday] = TRUE () )

Sales per workday = DIVIDE ( [Sales], [Workdays] )

Workdays in month = CO.WorkdaysBetween ( EOMONTH ( TODAY (), -1 ), EOMONTH ( TODAY (), 0 ) )

Workdays elapsed = CO.WorkdaysBetween ( EOMONTH ( TODAY (), -1 ), TODAY () )

Month-end forecast =
    DIVIDE (
        CALCULATE ( [Sales], DATESBETWEEN ( 'Calendar'[Date], EOMONTH ( TODAY (), -1 ) + 1, TODAY () ) ),
        [Workdays elapsed]
    ) * [Workdays in month]
```

Performance: the functions compute holidays on the fly, so they're portable. For very large fact tables, materialize `IsWorkday` in your calendar table and count with `CALCULATE` over the calendar.

</details>

## Customize

Your own non-working days. Only edit `CO.Rule.ExtraNonWorkingDays`. Each row is `( Date, Reason, Applies? )`:

```dax
( DATE ( yearNumber, 1, 1 ), "(empty template)", FALSE () )
, ( DATE ( yearNumber, 12, 24 ), "Christmas Eve (company policy)", TRUE () )   // every year
, ( DATE ( 2027, 3, 15 ), "Decreed civic day", yearNumber = 2027 )             // 2027 only
```

These days count as non-working in `CO.IsWorkday`, `CO.WorkdaysBetween` and `CO.AddWorkdays`, but not in `CO.IsHoliday`, which remains the national calendar only.

If the law changes. Each holiday in `CO.Holidays` has `ValidFrom` and `ValidTo`. If the Constitutional Court strikes down Law 2578 with effect from 2027, replace Chiquinquirá's `9999` with `2026`: July 13, 2026 remains a holiday and it disappears from 2027 on.

Keeping the core (`CO.*`) separate from your rules (`CO.Rule.*`) lets you upgrade without losing your settings: keep a copy of your `CO.Rule.ExtraNonWorkingDays` and paste it back after upgrading.

## How it works

The full explanation is in [en/ALGORITHMS.md](en/ALGORITHMS.md): Easter step by step, the Emiliani Law, validity ranges, counting and adding workdays, and how it was validated. Those checks can be reproduced with `python tools/validate.py`.

<details>
<summary>Repository structure</summary>

```
es/        Spanish version: functions, tests, TMDL installer, algorithms, sample data
en/        English version (same files, English names)
daxlib/    DAX Lib package, generated from the English version
docs/      README images
tools/     Build scripts, Python reference implementation and validate.py
```

`tools/build_tmdl.py` builds each `functions.tmdl` from the `.dax` files, and `tools/build_daxlib.py` builds the DAX Lib package. Always edit the `.dax` files and rebuild. If you save your report as a Power BI project (`.pbip`), the functions end up in `definition/functions.tmdl`, ready for version control.

</details>

## Coming soon to DAX Lib

The English version will be published on [DAX Lib](https://daxlib.org) as the `Colquida.Holidays.Colombia` package, with the same functions under that prefix (for example, `Colquida.Holidays.Colombia.IsWorkday`).

## Disclaimer

> [!IMPORTANT]
> This library implements the legislation in force as of November 2026. It is not legal advice: when new decrees or rulings appear, check the official sources and the [CHANGELOG](en/CHANGELOG.md).

Sources: Law 51 of 1983 (Emiliani Law), moving holidays to Monday; Law 2578 of 2026, article 6, Day of Our Lady of the Rosary of Chiquinquirá (July 9) as a national holiday, moved according to Law 51 of 1983.

## Author

Jonathan Torres Benítez ([@Colquida](https://github.com/Colquida))

If you find a bug or want to adapt it to another country, open an *issue*.

## License

[MIT](LICENSE).
