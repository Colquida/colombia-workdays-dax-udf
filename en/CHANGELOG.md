# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the library uses [semantic versioning](https://semver.org/): MAJOR.MINOR.PATCH.

The English and Spanish versions share version numbers: both implement the same logic.

## [1.1.0] — 2026-11-25

### Added
- First English version of the library (`CO.Holidays`, `CO.IsWorkday`, `CO.WorkdaysBetween`, `CO.AddWorkdays`…), equivalent to the Spanish 1.1.0.
- `[LocalName]` column in `CO.Holidays` with the official Spanish holiday name.
- Validity per holiday (`ValidFrom`, `ValidTo`): law changes no longer alter earlier years.
- `CO.Rule.ExtraNonWorkingDays`: company-specific or decreed non-working days (empty by default).
- `CO.NonWorkingDays` and `CO.NonWorkingReason`: national holidays + custom rules.
- `CO.LibraryVersion`.
- `functions.tmdl` to install from TMDL view.
- 40 unit tests, covering 2025–2028, the 1984 floor, and the inverse and additivity properties.

## Spanish version history

- **1.1.0 (2026-11-20):** validity per holiday, custom rules, dynamic calendar, tests for 2027–2028.
- **1.0.0 (2026-11-18):** first version.
