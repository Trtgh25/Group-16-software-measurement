# BK8 – Symbolic execution

## Methods under test

- process_collection()
- _price_no_show()

## Symbolic inputs

- B = booking ID
- M = member ID
- V = vehicle
- S = booking start time
- E = booking end time
- N = current time
- D = starting mileage
- P = original booking price

## Vehicle collection execution tree

```mermaid
flowchart TD
    A{B is a string?}
    A -->|No| P1[Booking not found]
    A -->|Yes| B{Booking exists?}
    B -->|No| P2[Booking not found]
    B -->|Yes| C{M is a string?}
    C -->|No| P3[Member not found]
    C -->|Yes| D{Member exists?}
    D -->|No| P4[Member not found]
    D -->|Yes| E{Member owns booking?}
    E -->|No| P5[Member mismatch]
    E -->|Yes| F{Booking confirmed?}
    F -->|No| P6[Invalid booking status]
    F -->|Yes| G{N before S?}
    G -->|Yes| P7[Too early to collect]
    G -->|No| H{More than 30 minutes late?}
    H -->|Yes| Q[Record no show]
    H -->|No| I{Booking has ended?}
    I -->|Yes| Q
    I -->|No| J{Vehicle exists?}
    J -->|No| P8[Vehicle unavailable]
    J -->|Yes| K{Vehicle available?}
    K -->|No| P9[Vehicle unavailable]
    K -->|Yes| L{Mileage is an integer?}
    L -->|No| P10[Invalid starting mileage]
    L -->|Yes| O{Mileage negative?}
    O -->|Yes| P11[Invalid starting mileage]
    O -->|No| P12[Activate booking and record mileage]
    Q --> R[Notify waiting members]
    R --> T[Calculate no show charges]
    T --> U[Return no show recorded]
```

## No show pricing execution tree

```mermaid
flowchart TD
    A{Pricing available?}
    A -->|No| P15[Billing pending]
    A -->|Yes| B{Original price stored?}
    B -->|Yes| C[Use stored price]
    B -->|No| D{Vehicle exists?}
    D -->|Yes| E[Get vehicle category]
    D -->|No| F[Use None as category]
    E --> G{Time charge succeeds?}
    F --> G
    G -->|No| P16[Record billing error]
    G -->|Yes| H[Use calculated price]
    C --> I{No show fee succeeds?}
    H --> J{No show fee succeeds?}
    I -->|Yes| P13[Save fee using stored price]
    J -->|Yes| P14[Save fee using calculated price]
    I -->|No| K[Billing pending]
    J -->|No| K
    P16 --> K
```

## Path conditions and test inputs

| Path | Path condition | Test input | Expected outcome |
|---|---|---|---|
| P1 | B is not a string | None | Booking not found |
| P2 | B does not exist | B9 | Booking not found |
| P3 | M is not a string | None | Member not found |
| P4 | M does not exist | M999 | Member not found |
| P5 | M differs from booking owner | M002 | Member mismatch |
| P6 | Status is not confirmed | cancelled | Collection rejected |
| P7 | N < S | 09:59:59 | Too early to collect |
| P8 | Vehicle does not exist | V999 | Vehicle unavailable |
| P9 | Vehicle unavailable | V002 | Collection rejected |
| P10 | D is not an integer | True | Invalid starting mileage |
| P11 | D < 0 | -1 | Invalid starting mileage |
| P12 | N = S + 30 minutes and N < E | 10:30 | Booking activated |
| P13 | N > S + 30 minutes and price stored | 10:31 | No show fee calculated |
| P14 | N = E and price missing | 10:30 | Original price and fee calculated |
| P15 | Pricing import fails | Missing pricing module | Billing pending |
| P16 | Vehicle missing and time charge fails | V999 and missing price | Billing error recorded |

## Test design

The execution trees were derived from the conditions
in the collection and no show pricing methods.

The booking starts at 10:00 on 10 January 2027.
The current time is controlled using a mock to allow
repeatable testing of collection boundaries.

The successful collection path checks that the booking
becomes active and the starting mileage and collection
time are recorded correctly.

Rejected collection attempts are checked against a
copy of the original booking data.

The no show paths check that the booking status changes,
the missed collection time is recorded and the waiting
list notification method is called.

Pricing functions are mocked to exercise stored prices,
calculated prices and unavailable pricing.

The separate fee calculation failure paths are shown
in the tree but are not individually exercised by
these symbolic tests.

## Corresponding tests

weaj1/test/whitebox/symbolic/test_bk8.py