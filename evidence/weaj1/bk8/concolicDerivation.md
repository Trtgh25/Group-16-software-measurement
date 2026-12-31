# BK8 – Concolic testing

## Methods under test

- process_collection()
- _price_no_show()

## Concrete seed (C01)

The initial execution uses a confirmed booking where
the member collects the vehicle exactly 30 minutes
after the scheduled start time.

| Input | Value |
|---|---|
| Booking ID | B1 |
| Member ID | M001 |
| Vehicle ID | V001 |
| Booking status | confirmed |
| Booking start | 2027-01-10 10:00 |
| Booking end | 2027-01-10 12:00 |
| Collection time | 2027-01-10 10:30:00 |
| Starting mileage | 15000 |
| Original price | 8.00 |
| Vehicle available | True |

The expected outcome is a successful collection
with the booking status changed to active.

## Path constraints

The successful seed follows these conditions.

1. The booking exists.
2. The member exists and owns the booking.
3. The booking status is confirmed.
4. The collection time is at or after the start time.
5. The collection time is within the 30 minute limit.
6. The booking has not ended.
7. The vehicle exists and is available.
8. The starting mileage is a nonnegative integer.

## Constraint negation

| Case | Parent | Constraint changed | New input | Expected result |
|---|---|---|---|---|
| C01 | None | None | Original seed | Collection accepted |
| C02 | C01 | Within collection limit | 10:30:01 | No show recorded |
| C03 | C01 | Booking has not ended | End time 10:30 | No show recorded |
| C04 | C02 | Fee calculation succeeds | Raise ValueError | Billing pending |
| C05 | C04 | Original price exists | Remove stored price | Price calculated and billing pending |

## Example derivation

For C01, the collection time is exactly 30 minutes
after the scheduled start time.

    collection_time <= start_time + 30 minutes
    10:30:00 <= 10:30:00

The collection is accepted because the booking has
not ended.

For C02, the collection limit condition is negated.

    collection_time > start_time + 30 minutes
    10:30:01 > 10:30:00

The member has exceeded the collection limit by one
second and a no show is recorded.

For C03, the booking end time condition is negated.

    collection_time >= end_time
    10:30:00 >= 10:30:00

Although the collection limit has not been exceeded,
the booking has ended and a no show is recorded.

## Pricing execution paths

C04 follows the same collection conditions as C02
but the cancellation fee calculation raises a
ValueError.

The no show remains recorded and the billing status
is set to pending.

C05 removes the stored price from C04. The original
time charge is calculated successfully before the
cancellation fee calculation fails.

Both cases check that the billing error is recorded
and no successful no show fee is stored.

## Test design

The current time is controlled using a mock to make
the collection boundary tests repeatable.

Pricing functions are mocked to exercise successful
and unsuccessful calculations independently.

The alternative inputs are derived by changing
selected conditions from previous executions.

The tests check booking status, billing status,
pricing calls and error handling.

## Corresponding tests

weaj1/test/whitebox/concolic/test_bk8.py