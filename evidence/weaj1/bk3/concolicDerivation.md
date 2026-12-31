# BK3 – Concolic testing

## Initial concrete input

| Parameter | Value |
|-----------|-------|
| Vehicle ID | V001 |
| Booking status | Confirmed |
| Existing booking | 10:00 to 12:00 |
| Requested booking | 11:00 to 13:00 |
| Booking date | 10 January 2027 |
| Expected outcome | Clash detected |

## Initial execution path

The initial seed satisfies the following conditions.

- An existing booking is present.
- The vehicle IDs match.
- The booking is neither cancelled nor completed.
- The requested start is before the existing end.
- The requested end is after the existing start.

The function returns True because both booking periods overlap.

## Condition negation and derived inputs

Alternative inputs were manually derived by reversing individual
conditions along the initial execution path.

| Test | Condition examined | Input | Expected result |
|------|--------------------|-------|-----------------|
| C01 | Original seed | 11:00 to 13:00 | True |
| C02 | Requested end <= existing start | 09:00 to 10:00 | False |
| C03 | Requested start >= existing end | 12:00 to 13:00 | False |
| C04 | Cancelled status | cancelled | False |
| C05 | Completed status | completed | False |
| C06 | Different vehicle | V002 | False |
| C07 | Additional overlapping record | Second booking from 12:00 to 14:00 | True |

## Test implementation

Seven scenarios are implemented across three test methods in
weaj1/test/whitebox/concolic/test_bk3.py.

C07 extends C03 by introducing a second booking to verify that
the search continues after encountering a non-overlapping record.