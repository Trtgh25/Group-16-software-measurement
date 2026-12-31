# BK3 – Concolic testing

## Method under test

BookingManager.check_booking_clash()

## Concrete seed (C01)

The initial execution uses a valid booking request
that overlaps an existing confirmed booking.

| Input | Value |
|---|---|
| Vehicle ID | V001 |
| Existing booking status | confirmed |
| Existing start | 2027-01-10 10:00 |
| Existing end | 2027-01-10 12:00 |
| Requested start | 2027-01-10 11:00 |
| Requested end | 2027-01-10 13:00 |
| Expected result | True |

## Path constraints

The initial execution satisfies these conditions.

1. The vehicle ID is a string.
2. The requested vehicle exists.
3. Both requested times can be parsed.
4. The requested end is after the requested start.
5. An existing booking is available to examine.
6. The existing booking belongs to the same vehicle.
7. The existing booking is neither cancelled nor completed.
8. The existing booking end is after its start.
9. The requested start is before the existing end.
10. The requested end is after the existing start.

## Constraint negation

| Case | Parent | Constraint changed | New input | Expected result |
|---|---|---|---|---|
| C01 | None | None | Original seed | True |
| C02 | C01 | Requested end after existing start | 09:00 to 10:00 | False |
| C03 | C01 | Requested start before existing end | 12:00 to 13:00 | False |
| C04 | C01 | Booking status reserves vehicle | cancelled | False |
| C05 | C01 | Booking status reserves vehicle | completed | False |
| C06 | C01 | Same vehicle | Existing vehicle V002 | False |
| C07 | C03 | No further bookings | Add overlapping second booking | True |
| C08 | C01 | Vehicle ID is a string | None | Vehicle not found |
| C09 | C01 | Vehicle exists | V999 | Vehicle not found |
| C10 | C01 | End time can be parsed | 13:60 | Invalid date or time format |
| C11 | C01 | End after start | 11:00 to 11:00 | Invalid requested period |
| C12 | C01 | Existing end after existing start | 10:00 to 10:00 | Invalid stored booking period |

## Example derivation

For C01, both overlap conditions are satisfied.

    requested_start < existing_end
    11:00 < 12:00

    requested_end > existing_start
    13:00 > 10:00

The method returns True.

For C02, the second overlap condition is negated
while maintaining a valid requested period.

    requested_end <= existing_start
    10:00 <= 10:00

The bookings are consecutive and the method
returns False.

For C03, the first overlap condition is negated.

    requested_start >= existing_end
    12:00 >= 12:00

The method returns False.

## Validation paths

C08 and C09 change the vehicle ID to exercise
invalid types and unknown vehicles.

C10 changes the requested end time to an invalid
minute value that cannot be parsed.

C11 negates the requested booking period constraint.

    requested_end <= requested_start
    11:00 <= 11:00

C12 negates the existing booking period constraint.

    existing_end <= existing_start
    10:00 <= 10:00

These validation failures raise ValueError.

## Test design

The initial overlapping booking provides the concrete
seed for subsequent executions.

Alternative inputs are derived by changing selected
path constraints while retaining the relevant
preceding conditions.

The tests exercise overlap detection, consecutive
bookings, excluded booking statuses, multiple records,
vehicle validation and invalid booking periods.

## Corresponding tests

weaj1/test/whitebox/concolic/test_bk3.py