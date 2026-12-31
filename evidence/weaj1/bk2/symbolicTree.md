# BK2 – Validate booking time windows

## Symbolic inputs

| Symbol | Meaning |
|--------|---------|
| S | Booking start time |
| E | Booking end time |
| N | Current time |
| D | Booking duration (E minus S) |

## Symbolic execution tree

```mermaid
flowchart TD
    A[Validate booking window] --> B{Start provided?}
    B -->|No| P1[P1: Missing start]
    B -->|Yes| C{End provided?}
    C -->|No| P2[P2: Missing end]
    C -->|Yes| F{Start can be parsed?}
    F -->|No| P3[P3: Invalid start]
    F -->|Yes| G{End can be parsed?}
    G -->|No| P4[P4: Invalid end]
    G -->|Yes| H{Exact start format?}
    H -->|No| P5[P5: Incorrect start format]
    H -->|Yes| I{Exact end format?}
    I -->|No| P6[P6: Incorrect end format]
    I -->|Yes| J{Start before now?}
    J -->|Yes| P7[P7: Past booking]
    J -->|No| K{End after start?}
    K -->|No| P8[P8: Invalid duration]
    K -->|Yes| L{Duration below 30 minutes?}
    L -->|Yes| P9[P9: Below minimum]
    L -->|No| M{Duration exceeds 7 days?}
    M -->|Yes| P10[P10: Above maximum]
    M -->|No| O{Start exceeds 30 days ahead?}
    O -->|Yes| P11[P11: Advance limit exceeded]
    O -->|No| P12[P12: Valid booking period]
```

## Path conditions

Each path assumes that all preceding validation checks have passed.
The current time is fixed at 1 January 2027, 10:00.

| Path | Condition | Test input | Outcome |
|------|-----------|------------|---------|
| P1 | S missing | Empty start | Rejected |
| P2 | E missing | Empty end | Rejected |
| P3 | S cannot be parsed | bad | Rejected |
| P4 | E cannot be parsed | bad | Rejected |
| P5 | S format mismatch | 2027-1-02 10:00 | Rejected |
| P6 | E format mismatch | 2027-01-2 11:00 | Rejected |
| P7 | S < N | 1 minute before N | Rejected |
| P8 | E <= S | Equal start and end | Rejected |
| P9 | D < 30 minutes | 29 minutes | Rejected |
| P10 | D > 7 days | 7 days and 1 minute | Rejected |
| P11 | S - N > 30 days | 30 days and 1 minute ahead | Rejected |
| P12 | All constraints satisfied | 30 days ahead, lasting 30 minutes | Accepted |

## Test implementation

The 12 identified paths are exercised through two test methods
in weaj1/test/whitebox/symbolic/test_bk2.py.

A fixed current time is supplied to make the tests repeatable
and allow precise evaluation of the booking time restrictions.