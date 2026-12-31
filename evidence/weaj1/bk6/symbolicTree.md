# BK6 – Symbolic execution

## Method under test

BookingManager.cancel_booking()

## Symbolic inputs

- B = booking ID
- M = member ID
- S = booking start time
- N = current time
- P = stored booking price
- V = vehicle ID

## Symbolic execution tree

```mermaid
flowchart TD
    A{B is a string?}
    A -->|No| P1[Booking not found]
    A -->|Yes| B{Booking exists?}
    B -->|No| P2[Booking not found]
    B -->|Yes| C{Member owns booking?}
    C -->|No| P3[Cancellation denied]
    C -->|Yes| D{Status confirmed?}
    D -->|No| P4[Invalid booking status]
    D -->|Yes| E{S greater than N?}
    E -->|No| P5[Booking already started]
    E -->|Yes| F{Pricing available?}
    F -->|No| P6[Pricing unavailable]
    F -->|Yes| G{Price stored?}
    G -->|No| H{Vehicle exists?}
    H -->|No| P7[Vehicle not found]
    H -->|Yes| I{Time charge succeeds?}
    I -->|No| P8[Invalid rate]
    I -->|Yes| J{Cancellation fee succeeds?}
    G -->|Yes| K{Cancellation fee succeeds?}
    K -->|No| P9[Invalid fee]
    K -->|Yes| P10[Cancel using stored price]
    J -->|Yes| P11[Cancel using calculated price]
    J -->|No| L[Cancellation fee error]
```

## Path conditions and test inputs

Each path assumes that the preceding validation
conditions have been satisfied unless stated otherwise.

| Path | Path condition | Test input | Expected outcome |
|---|---|---|---|
| P1 | B is not a string | None | Booking not found |
| P2 | B does not exist | B9 | Booking not found |
| P3 | M differs from booking owner | M002 | Cancellation denied |
| P4 | Status is not confirmed | cancelled | Cancellation rejected |
| P5 | S <= N | 12:00 cancellation | Booking already started |
| P6 | Pricing import fails | Missing pricing module | Pricing unavailable |
| P7 | P is missing and V is unknown | V999 | Vehicle not found |
| P8 | Time charge raises ValueError | Invalid rate | Pricing error returned |
| P9 | Cancellation fee raises ValueError with stored price | Invalid fee | Pricing error returned |
| P10 | P exists and fee calculation succeeds | Price = 8 | Booking cancelled |
| P11 | P is missing and both calculations succeed | Calculated price = 8 | Booking cancelled |

## Test design

The symbolic paths were derived manually from the
conditions in cancel_booking().

The current time is fixed at 2027-01-10 10:00:30
and the booking starts at 2027-01-10 12:00.

Pricing is mocked to exercise successful calculations,
missing dependencies and calculation failures.

Rejected cancellations are checked against a copy of
the original booking data to confirm that no changes
were saved.

Successful cancellations check the booking status,
original price, cancellation fee, cancellation percentage
and the accuracy of the saved cancellation timestamp.

## Path coverage limitation

The additional path where the original price is
calculated successfully but the cancellation fee
calculation subsequently fails is shown in the tree
but is not separately exercised by these symbolic tests.

## Corresponding tests

weaj1/test/whitebox/symbolic/test_bk6.py