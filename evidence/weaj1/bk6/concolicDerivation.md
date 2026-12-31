# BK6 – Concolic testing

## Method under test

BookingManager.cancel_booking()

## Concrete seed (C01)

The initial execution uses a confirmed booking with
a stored price and a valid cancellation time.

| Input | Value |
|---|---|
| Booking ID | B1 |
| Member ID | M001 |
| Vehicle ID | V001 |
| Booking status | confirmed |
| Booking start | 2027-01-10 12:00 |
| Booking end | 2027-01-10 14:00 |
| Cancellation time | 2027-01-10 10:00:30 |
| Original price | 8.00 |
| Mocked cancellation percentage | 50% |
| Mocked cancellation fee | 4.00 |

## Path constraints

The successful seed follows these conditions.

1. The booking ID is valid and exists.
2. The requesting member owns the booking.
3. The booking status is confirmed.
4. The cancellation time is before the booking start.
5. Pricing is available.
6. The original booking price is stored.
7. The cancellation fee calculation succeeds.

## Constraint negation

| Case | Parent | Constraint changed | New input | Expected result |
|---|---|---|---|---|
| C01 | None | None | Original seed | Cancellation accepted |
| C02 | C01 | Cancellation before start | Current time = 12:00 | Cancellation rejected |
| C03 | C01 | Stored price exists | Remove price | Original price recalculated |
| C04 | C03 | Fee calculation succeeds | Raise ValueError | Cancellation rejected |

## Example derivation

For C01, the cancellation time is before the booking
start time.

    cancellation_time < start_time
    10:00:30 < 12:00:00

For C02, this condition is negated.

    cancellation_time >= start_time
    12:00:00 >= 12:00:00

The cancellation is rejected because the booking
has already started.

For C03, the stored price condition is negated.

    price is not None

This becomes:

    price is None

The original booking price must therefore be calculated
before calculating the cancellation fee.

C04 follows the same execution path as C03 until the
cancellation fee calculation raises a ValueError.

The cancellation is rejected and the original booking
remains unchanged.

## Test design

The current time is controlled using a mock to make
the tests repeatable.

The pricing functions are mocked to exercise successful
and unsuccessful calculations independently.

Successful cancellations check the stored booking details
and rejected cancellations check that the original booking
data remains unchanged.

The concrete seed also checks that the saved cancellation
timestamp retains its seconds.

## Corresponding tests

weaj1/test/whitebox/concolic/test_bk6.py