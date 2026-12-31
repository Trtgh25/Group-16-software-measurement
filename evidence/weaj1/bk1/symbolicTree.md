# BK1 – Create a vehicle booking

## Symbolic execution tree

The following symbolic inputs show the parameters and
conditions used by create_booking().

| Symbol | Meaning |
|--------|---------|
| M | Member ID |
| V | Vehicle ID |
| S | Booking start time |
| E | Booking end time |
| N | Current time |

Each path assumes that all preceding validation checks have passed.

```mermaid
flowchart TD
    A[Create booking] --> B{Member ID provided?}
    B -->|No| P1[P1: Member ID required]
    B -->|Yes| C{Member exists?}
    C -->|No| P2[P2: Member not found]
    C -->|Yes| D{Member eligible?}
    D -->|No| P3[P3: Member ineligible]
    D -->|Yes| F{Vehicle ID provided?}
    F -->|No| P4[P4: Vehicle ID required]
    F -->|Yes| G{Vehicle exists?}
    G -->|No| P5[P5: Vehicle not found]
    G -->|Yes| H{Vehicle available?}
    H -->|No| P6[P6: Vehicle unavailable]
    H -->|Yes| I{Start time provided?}
    I -->|No| P7[P7: Missing start time]
    I -->|Yes| J{End time provided?}
    J -->|No| P8[P8: Missing end time]
    J -->|Yes| K{Valid start format?}
    K -->|No| P9[P9: Invalid start format]
    K -->|Yes| L{Valid end format?}
    L -->|No| P10[P10: Invalid end format]
    L -->|Yes| O{Start before current time?}
    O -->|Yes| P11[P11: Past booking]
    O -->|No| Q{End after start?}
    Q -->|No| P12[P12: Invalid duration]
    Q -->|Yes| P13[P13: Booking confirmed]
```

## Path conditions and test inputs

| Path | Condition | Test input | Outcome |
|------|-----------|------------|---------|
| P1 | M is empty | "" | Rejected |
| P2 | M is unknown | M999 | Rejected |
| P3 | M is ineligible | M002 | Rejected |
| P4 | V is empty | "" | Rejected |
| P5 | V is unknown | V999 | Rejected |
| P6 | V is unavailable | V002 | Rejected |
| P7 | S is empty | "" | Rejected |
| P8 | E is empty | "" | Rejected |
| P9 | S cannot be parsed | bad | Rejected |
| P10 | E cannot be parsed | bad | Rejected |
| P11 | S < N | 5 minutes before N | Rejected |
| P12 | S >= N and E <= S | E equals S | Rejected |
| P13 | S >= N and E > S | E is 60 minutes after S | Confirmed |

## Test implementation

The 13 identified paths are exercised through four test methods
in weaj1/test/whitebox/symbolic/test_bk1.py.

The current time is controlled during time dependent tests to
make the results repeatable.