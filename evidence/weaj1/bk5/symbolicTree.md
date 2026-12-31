# BK5 – Symbolic execution

## Method under test

BookingManager.modify_booking()

## Symbolic inputs

- B = booking ID
- M = member ID
- D = proposed booking changes
- V = proposed vehicle ID
- S = proposed start time
- E = proposed end time
- N = current time

## Symbolic execution tree

```mermaid
flowchart TD
    A{B is a string?}
    A -->|No| P1[Booking not found]
    A -->|Yes| B{Booking exists?}
    B -->|No| P2[Booking not found]
    B -->|Yes| C{Member owns booking?}
    C -->|No| P3[Modification denied]
    C -->|Yes| D{Status confirmed?}
    D -->|No| P4[Invalid status]
    D -->|Yes| E{Original start after N?}
    E -->|No| P5[Booking already started]
    E -->|Yes| F{D is a dictionary?}
    F -->|No| P6[Invalid changes]
    F -->|Yes| G{D contains changes?}
    G -->|No| P7[Empty changes]
    G -->|Yes| H{Only allowed fields?}
    H -->|No| P8[Unsupported fields]
    H -->|Yes| I{Valid booking window?}
    I -->|No| P9[Invalid booking window]
    I -->|Yes| J{V is a string?}
    J -->|No| P10[Vehicle not found]
    J -->|Yes| K{Vehicle exists?}
    K -->|No| P11[Vehicle not found]
    K -->|Yes| L{Vehicle available?}
    L -->|No| P12[Vehicle unavailable]
    L -->|Yes| O{Booking clash?}
    O -->|Yes| P13[Booking conflict]
    O -->|No| Q{Pricing imported?}
    Q -->|No| P14[Pricing unavailable]
    Q -->|Yes| R{Price calculation succeeds?}
    R -->|ValueError| P15[Pricing error]
    R -->|Yes| P16[Save changes and return booking ID]
```

## Path conditions and test inputs

Each path assumes that all preceding checks have passed
unless stated otherwise.

| Path | Path condition | Test input | Expected outcome |
|---|---|---|---|
| P1 | B is not a string | None | Booking not found |
| P2 | B does not exist | B9 | Booking not found |
| P3 | M differs from booking owner | M002 | Modification denied |
| P4 | Status is not confirmed | cancelled | Modification rejected |
| P5 | Original start <= N | 2027-01-01 10:00 | Modification rejected |
| P6 | D is not a dictionary | None | Invalid booking changes |
| P7 | D is empty | {} | Invalid booking changes |
| P8 | D contains unsupported fields | price = 0 | Invalid booking changes |
| P9 | E <= S | End equals start | Invalid booking window |
| P10 | V is not a string | None | Vehicle not found |
| P11 | V does not exist | V999 | Vehicle not found |
| P12 | Vehicle availability is false | V002 | Vehicle unavailable |
| P13 | Another booking overlaps | V003 with existing booking | Booking conflict |
| P14 | Pricing import fails | Missing pricing module | Pricing unavailable |
| P15 | Pricing raises ValueError | Invalid rate | Pricing error returned |
| P16 | All checks pass | Extend booking by one hour | Booking updated |

## Test design

The execution tree was derived manually from the decisions
in modify_booking(). Compound conditions were separated to
exercise their individual outcomes.

The current time is fixed at 2027-01-01 10:00 to make the
tests repeatable. Pricing is mocked to exercise successful
and unsuccessful calculations independently.

Rejected modifications are checked against a copy of the
original bookings to confirm that no changes were saved.

The successful path checks that the original booking ID is
retained and the booking price is recalculated.

## Corresponding tests

weaj1/test/whitebox/symbolic/test_bk5.py