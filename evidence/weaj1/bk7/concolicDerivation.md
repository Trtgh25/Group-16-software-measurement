# BK7 – Concolic testing

## Methods under test

- manage_waiting_list()
- remove_expired_requests()
- notify_waiting_members()

## Concrete seed (C01)

An eligible member joins the waiting list for an
unavailable vehicle. The vehicle becomes available
one second before the requested booking starts.

| Input | Value |
|---|---|
| Member ID | M001 |
| Vehicle ID | V002 |
| Requested start | 2027-01-02 10:00 |
| Requested end | 2027-01-02 11:00 |
| Request creation time | 2027-01-02 09:00 |
| Notification check time | 2027-01-02 09:59:59 |
| Initial vehicle availability | False |
| Updated vehicle availability | True |
| Booking clash | False |

The expected outcome is that the member receives a
notification and the request is removed from the
waiting list.

## Path constraints

The successful seed follows these conditions.

1. The member exists and is eligible.
2. The vehicle exists.
3. The requested booking window is valid.
4. The vehicle is initially unavailable.
5. No identical waiting request exists.
6. The requested start time is after the current time.
7. The vehicle becomes available.
8. No existing booking overlaps the requested period.

## Constraint negation

| Case | Parent | Constraint changed | New input | Expected result |
|---|---|---|---|---|
| C01 | None | None | Original seed | Member notified |
| C02 | C01 | Request has not expired | Current time 10:00:00 | Request removed without notification |
| C03 | C01 | Vehicle available | Availability false | Request remains pending |
| C04 | C01 | No booking clash | Existing booking starts at 10:59 | Request remains pending |
| C05 | C04 | Booking clash exists | Existing booking starts at 11:00 | Member notified |

## Example derivation

For C01, the requested start time is after the
current time.

    requested_start > current_time
    10:00:00 > 09:59:59

For C02, this condition is negated.

    requested_start <= current_time
    10:00:00 <= 10:00:00

The request has expired and is removed without
sending a notification.

For C04, an existing booking overlaps the requested
period by one minute.

    requested_end > existing_start
    11:00 > 10:59

The request remains on the waiting list.

For C05, the existing booking is moved forward
by one minute.

    requested_end <= existing_start
    11:00 <= 11:00

The booking periods no longer overlap and the
member can be notified.

## Test design

The current time is controlled using a mock to make
the tests repeatable.

Alternative inputs are derived by changing selected
conditions from the successful execution.

The tests check both the waiting list and notification
records after each execution to confirm the expected
changes in system state.

## Corresponding tests

weaj1/test/whitebox/concolic/test_bk7.py