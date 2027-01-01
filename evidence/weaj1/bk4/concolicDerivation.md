# BK4 – Concolic testing

## Initial concrete input

| Parameter | Value |
|-----------|-------|
| Member ID | M001 |
| Vehicle ID | V001 |
| Booking date | 10 January 2027 |
| Booking status | Confirmed |
| Start date filter | 9 January 2027 |
| End date filter | 11 January 2027 |
| Expected outcome | Matching booking returned |

## Initial execution path

The initial seed satisfies the following conditions.

- Member exists.
- All filter keys are supported.
- Both dates have valid formats.
- The date range is valid.
- The selected status and vehicle are valid.
- The booking belongs to the requesting member.
- The booking falls within the selected date range.
- The booking matches the status and vehicle filters.

## Condition negation and derived inputs

Alternative inputs were manually derived by changing individual
conditions from the initial seed.

| Test | Condition examined | Input | Expected outcome |
|------|--------------------|-------|------------------|
| C01 | Original seed | All filters match | Booking returned |
| C02 | Vehicle mismatch | V002 | No bookings found |
| C03 | Status mismatch | cancelled | No bookings found |
| C04 | Booking after end date | 9 January 2027 | No bookings found |
| C05 | Booking before start date | 11 January 2027 | No bookings found |
| C06 | Different member | M002 | No bookings found |
| C07 | Unknown vehicle | V999 | Invalid vehicle ID |
| C08 | Unsupported status | unknown | Invalid booking status |
| C09 | Reversed date range | 12 January 2027 start | Invalid date range |
| C10 | Invalid date format | bad | Invalid date format |
| C11 | Unsupported filter key | price | Invalid filters |

## Test implementation

The 11 scenarios are implemented across four test methods in
weaj1/test/whitebox/concolic/test_bk4.py.

The tests distinguish between invalid filter requests and valid
requests that return no matching bookings.