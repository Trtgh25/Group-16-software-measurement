# BK5 – Concolic testing

## Method under test

BookingManager.modify_booking()

## Concrete seed (C01)

The initial execution uses a valid booking modification.
Two confirmed bookings exist for the same vehicle.

| Input | Value |
|---|---|
| Booking ID | B1 |
| Member ID | M001 |
| Vehicle ID | V001 |
| Current time | 2027-01-01 10:00 |
| Original start | 2027-01-02 10:00 |
| Original end | 2027-01-02 11:00 |
| Proposed end | 2027-01-02 12:00 |
| Next booking start | 2027-01-02 12:00 |
| Next booking end | 2027-01-02 13:00 |
| Updated price | 20 |

The proposed booking ends exactly when the next booking
starts, allowing the modification without a clash.

## Path constraints

The successful seed follows these conditions.

1. The booking ID exists and is a string.
2. The requesting member owns the booking.
3. The booking is confirmed and has not started.
4. The proposed changes contain only permitted fields.
5. The proposed booking window is valid.
6. The vehicle exists and is available.
7. The proposed times do not overlap another booking.
8. Pricing is available and calculation succeeds.

## Constraint negation

| Case | Constraint changed | New input | Expected result |
|---|---|---|---|
| C01 | None | Original seed | Modification accepted |
| C02 | No overlap | End time 12:01 | Booking clash |
| C03 | Duration >= 30 minutes | End time 10:29 | Duration rejected |
| C04 | Vehicle available | V002 | Vehicle unavailable |
| C05 | Only permitted fields | Add price = 0 | Invalid changes |
| C06 | Member owns booking | M002 | Modification denied |
| C07 | Booking exists | B9 | Booking not found |
| C08 | Pricing succeeds | Raise ValueError | Pricing error returned |

## Example derivation

For C01, the proposed end time is equal to the start
time of the next booking.

    proposed_end <= next_start
    12:00 <= 12:00

The condition is negated for C02.

    proposed_end > next_start
    12:01 > 12:00

The modified booking overlaps the next booking by one
minute and must be rejected.

For C03, the minimum duration constraint is negated.

    duration >= 30 minutes

The proposed end time is changed to 10:29.

    duration = 29 minutes
    duration < 30 minutes

The modification must therefore be rejected.

## Test design

The current time is fixed to make the tests repeatable.
Pricing is mocked to control successful and unsuccessful
calculations.

Each rejected modification is checked against the original
booking data to confirm that no changes were saved.

## Corresponding tests

weaj1/test/whitebox/concolic/test_bk5.py