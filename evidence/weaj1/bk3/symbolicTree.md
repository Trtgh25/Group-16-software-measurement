# BK3 – Detect booking clashes

## Symbolic inputs

| Symbol | Meaning |
|--------|---------|
| V | Requested vehicle ID |
| S | Requested start time |
| E | Requested end time |
| BS | Existing booking start time |
| BE | Existing booking end time |
| B | Existing booking status |

## Symbolic execution tree

```mermaid
flowchart TD
    A[Check booking clash] --> C{Any booking records?}
    C -->|No| P1[P1: No clash]
    C -->|Yes| D{Same vehicle?}
    D -->|No| P2[P2: Ignore different vehicle]
    D -->|Yes| F{Booking status?}
    F -->|Cancelled| P3[P3: Ignore cancelled booking]
    F -->|Completed| P4[P4: Ignore completed booking]
    F -->|Other| G{Requested start before existing end?}
    G -->|No| P5[P5: No overlap]
    G -->|Yes| H{Requested end after existing start?}
    H -->|No| P6[P6: No overlap]
    H -->|Yes| P7[P7: Clash detected]
    P3 --> J{Another overlapping confirmed booking?}
    J -->|Yes| P8[P8: Later clash detected]
    J -->|No| K[No clash]
```

## Path conditions

The existing booking is for vehicle V001 between 10:00 and
12:00 on 10 January 2027.

| Path | Condition | Test input | Expected result |
|------|-----------|------------|-----------------|
| P1 | No existing bookings | Empty dictionary | False |
| P2 | Different vehicle | V002 | False |
| P3 | B = cancelled | Cancelled booking | False |
| P4 | B = completed | Completed booking | False |
| P5 | S >= BE | 12:00 to 13:00 | False |
| P6 | S < BE and E <= BS | 09:00 to 10:00 | False |
| P7 | S < BE and E > BS | 11:00 to 13:00 | True |
| P8 | Cancelled booking followed by a clash | Two records | True |

## Test implementation

Eight representative scenarios are exercised through four test
methods in weaj1/test/whitebox/symbolic/test_bk3.py.

The tests verify the overlap condition, excluded booking statuses,
consecutive bookings and the handling of multiple booking records.

Bookings that start exactly when another booking ends are permitted.