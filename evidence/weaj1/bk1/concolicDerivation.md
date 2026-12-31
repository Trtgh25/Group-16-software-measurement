# BK1 – Concolic testing

## Initial concrete input

The initial seed represents a valid booking request.

| Parameter | Value |
|-----------|-------|
| Member ID | M001 |
| Vehicle ID | V001 |
| Start time | Current time |
| End time | Current time + 60 minutes |
| Expected outcome | Booking confirmed |

## Initial execution path

The seed follows the following conditions.

- Member ID is provided.
- Member exists and is eligible.
- Vehicle ID is provided.
- Vehicle exists and is available.
- Both dates are provided.
- Both dates have valid formats.
- Start time is greater than or equal to the current time.
- End time is greater than the start time.

## Condition negation

Alternative inputs were manually derived by negating conditions
along the initial execution path while preserving earlier checks.

| Test | Condition negated | New input | Expected outcome |
|------|-------------------|-----------|------------------|
| C01 | None | Original seed | Confirmed |
| C02 | End > Start | End = Start | Invalid duration |
| C03 | Start >= Now | Start = Now minus 1 minute | Past booking |
| C04 | Valid end format | End = bad | Invalid format |
| C05 | Valid start format | Start = bad | Invalid format |
| C06 | End provided | End = empty | Missing date |
| C07 | Start provided | Start = empty | Missing date |
| C08 | Vehicle available | V002 | Unavailable vehicle |
| C09 | Vehicle exists | V999 | Vehicle not found |
| C10 | Vehicle ID provided | Empty vehicle ID | Vehicle ID required |
| C11 | Member eligible | M002 | Ineligible member |
| C12 | Member exists | M999 | Member not found |
| C13 | Member ID provided | Empty member ID | Member ID required |

## Test implementation

The 13 scenarios are implemented across four test methods in
weaj1/test/whitebox/concolic/test_bk1.py.

The tests check the returned result and verify that rejected
requests leave existing bookings unchanged.