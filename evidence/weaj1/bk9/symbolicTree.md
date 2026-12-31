# BK9 – Symbolic execution

## Method under test

BookingManager.process_return()

## Symbolic inputs

- B = booking ID
- V = vehicle ID
- R = return mileage
- S = starting mileage
- M = current vehicle mileage
- C = collection time
- D = scheduled return time
- N = actual return time

## Vehicle return execution tree

```mermaid
flowchart TD
    A{B is a string?}
    A -->|No| P1[Booking not found]
    A -->|Yes| B{Booking exists?}
    B -->|No| P2[Booking not found]
    B -->|Yes| C{V is a string?}
    C -->|No| P3[Vehicle not found]
    C -->|Yes| D{Vehicle exists?}
    D -->|No| P4[Vehicle not found]
    D -->|Yes| E{Vehicle matches booking?}
    E -->|No| P5[Vehicle mismatch]
    E -->|Yes| F{Booking active?}
    F -->|No| P6[Invalid booking status]
    F -->|Yes| G{Mileage is an integer?}
    G -->|No| P7[Invalid return mileage]
    G -->|Yes| H{Mileage negative?}
    H -->|Yes| P8[Invalid return mileage]
    H -->|No| I{Below starting mileage?}
    I -->|Yes| P9[Mileage cannot decrease]
    I -->|No| J{Below vehicle mileage?}
    J -->|Yes| P10[Mileage cannot decrease]
    J -->|No| K{Return before collection?}
    K -->|Yes| P11[Invalid return time]
    K -->|No| L{Return after scheduled time?}
    L -->|Yes| O[Mark return as late]
    L -->|No| Q[Mark return as on time or early]
    O --> T[Complete booking]
    Q --> T
    T --> U[Update vehicle mileage]
    U --> W[Notify waiting members]
    W --> X[Calculate return charges]
```

## Billing execution tree

```mermaid
flowchart TD
    A{Pricing available?}
    A -->|No| P14[Pricing unavailable]
    A -->|Yes| B{Mileage calculation succeeds?}
    B -->|No| P15[Mileage calculation error]
    B -->|Yes| C{Late fee calculation succeeds?}
    C -->|No| P16[Late fee calculation error]
    C -->|Yes| D[Store mileage charge and late fee]
    D --> E[Set billing status to calculated]
    P14 --> F[Record billing error]
    P15 --> F
    P16 --> F
    F --> G[Set billing status to pending]
    E --> H[Return booking ID]
    G --> H
```

## Path conditions and test inputs

| Path | Path condition | Test input | Expected outcome |
|---|---|---|---|
| P1 | B is not a string | None | Booking not found |
| P2 | B does not exist | B9 | Booking not found |
| P3 | V is not a string | None | Vehicle not found |
| P4 | V does not exist | V999 | Vehicle not found |
| P5 | V differs from booked vehicle | V003 | Vehicle mismatch |
| P6 | Status is not active | completed | Return rejected |
| P7 | R is not an integer | True | Invalid return mileage |
| P8 | R < 0 | -1 | Invalid return mileage |
| P9 | R < S | 14999 | Mileage rejected |
| P10 | R >= S and R < M | R = 15030, M = 15031 | Mileage rejected |
| P11 | N < C | 09:59 | Return rejected |
| P12 | N = D and pricing succeeds | 12:00 | Return completed without late fee |
| P13 | N > D and pricing succeeds | 12:16:30 | Return completed with late fee |
| P14 | Pricing import fails | Missing pricing module | Billing pending |
| P15 | Mileage calculation raises ValueError | Invalid mileage | Billing pending |
| P16 | Late fee calculation raises ValueError | Invalid fee | Billing pending |

## Test design

The execution trees were derived from the conditions
in the process_return() method.

The booking is active with a starting mileage of
15000 miles. The collection time is 10:00 and the
scheduled return time is 12:00 on 10 January 2027.

The current time is controlled using a mock to make
the return time tests repeatable.

Rejected returns are checked against copies of the
original booking and vehicle data to confirm that
neither record has changed.

Successful returns check the completed booking status,
miles driven, updated vehicle mileage and billing status.

The late return test checks that the saved return
timestamp retains its seconds.

The waiting list notification method is mocked to
check that it is called after a successful return.

Pricing functions are mocked to exercise successful
calculations and billing failures independently.

When pricing fails, the booking remains completed
and the billing status is set to pending.

## Corresponding tests

weaj1/test/whitebox/symbolic/test_bk9.py