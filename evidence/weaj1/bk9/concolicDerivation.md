# BK9 – Concolic testing

## Method under test

BookingManager.process_return()

## Concrete seed (C01)

The initial execution uses an active booking where
the vehicle is returned exactly at the scheduled
return time with valid mileage.

| Input | Value |
|---|---|
| Booking ID | B1 |
| Vehicle ID | V001 |
| Booking status | active |
| Collection time | 2027-01-10 10:00 |
| Scheduled return | 2027-01-10 12:00 |
| Actual return | 2027-01-10 12:00:00 |
| Starting mileage | 15000 |
| Current vehicle mileage | 15000 |
| Return mileage | 15030 |
| Miles driven | 30 |
| Mocked mileage charge | 2.00 |
| Mocked late fee | 0.00 |

The expected outcome is a completed booking with
updated vehicle mileage and calculated billing.

## Path constraints

The successful seed follows these conditions.

1. The booking ID exists and is a string.
2. The vehicle ID exists and is a string.
3. The vehicle matches the booking.
4. The booking status is active.
5. The return mileage is a nonnegative integer.
6. The return mileage is at least the starting mileage.
7. The return mileage is at least the current vehicle mileage.
8. The return time is at or after collection.
9. The return time is at or before the scheduled return.
10. Both pricing calculations succeed.

## Constraint negation

| Case | Parent | Constraint changed | New input | Expected result |
|---|---|---|---|---|
| C01 | None | None | Original seed | Return completed |
| C02 | C01 | Return on time | 12:00:01 | Late return recorded |
| C03 | C01 | Positive distance driven | Return mileage 15000 | Zero miles driven |
| C04 | C03 | Mileage at least starting mileage | Return mileage 14999 | Return rejected |
| C05 | C03 | Mileage at least vehicle mileage | Vehicle mileage 15001 | Return rejected |
| C06 | C01 | Late fee calculation succeeds | Raise ValueError | Billing pending |

## Example derivation

For C01, the actual return time is equal to the
scheduled return time.

    actual_return <= scheduled_return
    12:00:00 <= 12:00:00

For C02, this condition is negated.

    actual_return > scheduled_return
    12:00:01 > 12:00:00

The vehicle is marked as returned late. The mocked
late fee remains zero.

## Mileage constraints

C03 explores the lower valid mileage boundary.

    return_mileage >= starting_mileage
    15000 >= 15000

The return is accepted with zero miles driven.

For C04, the starting mileage constraint is negated.

    return_mileage < starting_mileage
    14999 < 15000

The return is rejected without changing the booking
or vehicle details.

C05 satisfies the starting mileage constraint but
violates the current vehicle mileage constraint.

    return_mileage >= starting_mileage
    15000 >= 15000

    return_mileage < current_vehicle_mileage
    15000 < 15001

The return is rejected because the recorded vehicle
mileage cannot decrease.

## Pricing execution path

C06 follows the successful seed until the late fee
calculation raises a ValueError.

The booking remains completed and the vehicle mileage
is updated. The billing status is set to pending and
the error is recorded.

## Test design

The current time is controlled using a mock to make
the return time tests repeatable.

Pricing functions are mocked to isolate the booking
logic from the pricing module.

Alternative inputs are derived from the concrete seed
by changing selected conditions and boundary values.

The tests check booking status, timestamp precision,
mileage updates, pricing calls and billing errors.

## Corresponding tests

weaj1/test/whitebox/concolic/test_bk9.py