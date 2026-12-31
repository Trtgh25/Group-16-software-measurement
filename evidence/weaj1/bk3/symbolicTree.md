# BK3 – Symbolic execution

## Method under test

BookingManager.check_booking_clash()

## Symbolic inputs

- V = requested vehicle ID
- S = requested start time
- E = requested end time
- BS = existing booking start time
- BE = existing booking end time
- ST = existing booking status

## Symbolic execution tree

```mermaid
flowchart TD
    A{Vehicle ID is a string?}
    A -->|No| P9[Vehicle not found]
    A -->|Yes| B{Vehicle exists?}
    B -->|No| P10[Vehicle not found]
    B -->|Yes| C{Requested times parse successfully?}
    C -->|No| P11[Invalid date or time format]
    C -->|Yes| D{End after start?}
    D -->|No| P12[Invalid requested period]
    D -->|Yes| E{More bookings to examine?}
    E -->|No| F[Return False]
    E -->|Yes| G{Same vehicle?}
    G -->|No| E
    G -->|Yes| H{Cancelled or completed?}
    H -->|Yes| E
    H -->|No| I[Parse existing booking times]
    I --> J{Existing end after start?}
    J -->|No| P13[Invalid stored booking period]
    J -->|Yes| K{S less than BE?}
    K -->|No| E
    K -->|Yes| L{E greater than BS?}
    L -->|No| E
    L -->|Yes| M[Return True]
```

## Path conditions and test inputs

The existing booking uses vehicle V001 and runs
from 10:00 to 12:00 on 10 January 2027 unless
a test changes these values.

| Path | Path condition | Test input | Expected outcome |
|---|---|---|---|
| P1 | No existing bookings | Empty booking dictionary | False |
| P2 | Different vehicle | Existing vehicle V002 | False |
| P3 | ST is cancelled | cancelled | False |
| P4 | ST is completed | completed | False |
| P5 | S >= BE | 12:00 to 13:00 | False |
| P6 | S < BE and E <= BS | 09:00 to 10:00 | False |
| P7 | S < BE and E > BS | 11:00 to 13:00 | True |
| P8 | Ignored record followed by overlap | Cancelled then confirmed | True |
| P9 | V is not a string | None | Vehicle not found |
| P10 | V does not exist | V999 | Vehicle not found |
| P11 | Requested time cannot be parsed | 25:00 | Invalid date or time format |
| P12 | E <= S | 11:00 to 11:00 | Invalid requested period |
| P13 | BE <= BS | 10:00 to 09:00 | Invalid stored booking period |

## Overlap condition

A clash exists when both overlap conditions are true.

    requested_start < existing_end
    AND
    requested_end > existing_start

Consecutive bookings are permitted because equality
does not satisfy both overlap conditions.

## Input validation

The requested vehicle must exist before existing
bookings are examined.

Requested and existing booking times are converted
to datetime objects before comparison.

The requested end time must be after the requested
start time. Existing booking periods are also
checked for chronological validity.

Invalid inputs raise ValueError while valid requests
return a Boolean result.

## Test design

The symbolic paths represent the validation decisions,
booking iteration, vehicle matching, booking status
and overlap conditions.

Separate paths exercise each outcome of the compound
overlap expression.

Multiple booking records are included to check that
an ignored booking does not stop the search before
a later conflicting reservation is examined.

## Cyclomatic complexity

Radon reports a cyclomatic complexity of 11 for
check_booking_clash() on the revised BK3 branch.

## Corresponding tests

weaj1/test/whitebox/symbolic/test_bk3.py