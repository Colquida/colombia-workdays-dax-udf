# Colquida.Holidays.Colombia

Colombian national holidays and business-day calculations for DAX, for any year from 1984 onward. Holidays are calculated from rules, not copied from a table, so the library keeps working in future years.

## What it covers

- Easter-based holidays (Maundy Thursday, Good Friday, Ascension, Corpus Christi, Sacred Heart), using the anonymous Gregorian algorithm.
- The Emiliani Law (Law 51 of 1983), which moves most holidays to the following Monday.
- Our Lady of Chiquinquirá (Law 2578 of 2026), from 2026 onward.
- A validity range per holiday, so a change in the law never rewrites earlier years.
- Years in which two holidays fall on the same day.
- Optional Saturday workdays.
- Holiday names in English, plus the official Spanish name.

## Main functions

| Function | Returns |
|---|---|
| `Colquida.Holidays.Colombia.Holidays ( yearNumber )` | Table: Date, Holiday, LocalName, Rule |
| `Colquida.Holidays.Colombia.IsHoliday ( inputDate )` | TRUE if the date is a national holiday |
| `Colquida.Holidays.Colombia.HolidayName ( inputDate )` | Holiday name, or blank |
| `Colquida.Holidays.Colombia.IsWorkday ( inputDate [, saturdayIsWorkday] )` | TRUE if the date is a workday |
| `Colquida.Holidays.Colombia.WorkdaysBetween ( startDate, endDate [, saturdayIsWorkday] )` | Workdays in the interval (start, end] |
| `Colquida.Holidays.Colombia.AddWorkdays ( inputDate, workdays [, saturdayIsWorkday] )` | Date after adding (or subtracting) workdays |
| `Colquida.Holidays.Colombia.NonWorkingDays ( yearNumber )` | Table: holidays plus custom rules |
| `Colquida.Holidays.Colombia.Easter ( yearNumber )` | Easter Sunday |

Functions under `Colquida.Holidays.Colombia.Internal` are helpers and are not meant to be called directly.

## Examples

```dax
IsWorkday = Colquida.Holidays.Colombia.IsWorkday ( 'Calendar'[Date] )

WorkdaysToResolve = Colquida.Holidays.Colombia.WorkdaysBetween ( Tickets[OpenDate], Tickets[CloseDate] )

SLADeadline = Colquida.Holidays.Colombia.AddWorkdays ( Tickets[OpenDate], 5 )
```

`WorkdaysBetween` counts workdays after the start date up to and including the end date, so a ticket opened on Monday and closed on Tuesday took 1 workday. With this convention, `WorkdaysBetween ( d, AddWorkdays ( d, n ) )` always returns `n`.

## Custom non-working days

`Colquida.Holidays.Colombia.Rule.ExtraNonWorkingDays` is empty by default. Edit it in your model to add company-specific days, such as December 24. Those days affect the workday functions but not `IsHoliday`, which always reflects the national calendar. Keep a copy of your edits: installing a new version of the package replaces this function.

## Notes

- For very large fact tables, materialize `IsWorkday` in your calendar table instead of calling the functions row by row.
- This library implements Colombian legislation in force as of November 2026. It is not legal advice.

The source code, the 40 unit tests, the full algorithm explanation and a Spanish version are available in the project repository.
