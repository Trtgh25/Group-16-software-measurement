# BK7 – Symbolic execution

## Methods under test

- manage_waiting_list()
- leave_waiting_list()
- remove_expired_requests()
- notify_waiting_members()

## Symbolic inputs

- M = member ID
- V = vehicle ID
- S = requested start time
- E = requested end time
- R = waiting request ID
- N = current time

## Joining the waiting list

```mermaid
flowchart TD
    A{M is a string?}
    A -->|No| P1[Member not found]
    A -->|Yes| B{Member exists?}
    B -->|No| P2[Member not found]
    B -->|Yes| C{Member eligible?}
    C -->|No| P3[Member ineligible]
    C -->|Yes| D{V is a string?}
    D -->|No| P4[Vehicle not found]
    D -->|Yes| F{Vehicle exists?}
    F -->|No| P5[Vehicle not found]
    F -->|Yes| G{Valid booking period?}
    G -->|No| P6[Invalid booking period]
    G -->|Yes| H[Remove expired requests]
    H --> I{Vehicle available?}
    I -->|Yes| J{Booking clash?}
    J -->|No| P7[Vehicle already available]
    J -->|Yes| K{More requests to check?}
    I -->|No| K
    K -->|Yes| L{Same member, vehicle and times?}
    L -->|Yes| P9[Duplicate request]
    L -->|No| K
    K -->|No| O[Generate request ID]
    O --> Q[Add request to waiting list]
    Q --> T[Return request ID]
```

## Leaving the waiting list

```mermaid
flowchart TD
    A[Remove expired requests]
    A --> B{More requests?}
    B -->|No| P12[Request not found]
    B -->|Yes| C{Request ID matches?}
    C -->|No| B
    C -->|Yes| D{Member owns request?}
    D -->|No| P13[Removal denied]
    D -->|Yes| P14[Remove request and return ID]
```

## Removing expired requests

```mermaid
flowchart TD
    A[Get current time]
    A --> B{More requests?}
    B -->|Yes| C{Start time greater than N?}
    C -->|Yes| D[Keep request]
    C -->|No| E[Discard expired request]
    D --> B
    E --> B
    B -->|No| F[Update waiting list]
```

## Notifying waiting members

```mermaid
flowchart TD
    A[Remove expired requests]
    A --> B{More requests?}
    B -->|No| C[Update waiting list with pending requests]
    B -->|Yes| D{Vehicle exists?}
    D -->|No| H[Keep request pending]
    D -->|Yes| E{Vehicle available?}
    E -->|No| H
    E -->|Yes| F{Booking clash?}
    F -->|Yes| H
    F -->|No| G[Create notification]
    G --> B
    H --> B
```

## Path conditions and test inputs

| Path | Path condition | Test input | Expected outcome |
|---|---|---|---|
| P1 | M is not a string | None | Member not found |
| P2 | M does not exist | M999 | Member not found |
| P3 | Member is ineligible | M002 | Request rejected |
| P4 | V is not a string | None | Vehicle not found |
| P5 | V does not exist | V999 | Vehicle not found |
| P6 | E equals S | 10:00 to 10:00 | Invalid booking period |
| P7 | Vehicle available without clash | V001 | Request rejected |
| P8 | Vehicle unavailable | V002 | Request added |
| P9 | Identical request exists | Same member, vehicle and times | Duplicate rejected |
| P10 | End time differs | End time 12:00 | New request added |
| P11 | Available vehicle has a clash | V001 with overlapping booking | Request remains pending |
| P12 | Request ID unknown | unknown | Request not found |
| P13 | Request belongs to another member | M002 | Removal denied |
| P14 | Request belongs to member | M001 | Request removed |
| P15 | S <= N or S > N | 10:00 and 10:01 | Expired request removed and future request retained |
| P16 | Vehicle unavailable | V002 | Requests remain pending |
| P17 | Vehicle missing | Remove V002 | Requests remain pending |
| P18 | Vehicle available without clash | Set V002 available | Members notified in joining order |

## Test design

The symbolic paths were derived manually from the
decisions in the four waiting list methods.

The current time is controlled using a mock to make
the tests repeatable.

The joining tests check member eligibility, vehicle
validity, booking periods, availability and duplicates.

The removal tests check request ownership and behaviour
when a request cannot be found.

The expiry tests compare the requested start time
against the current time.

The notification tests check that requests remain
pending when a vehicle is unavailable, missing or
already booked.

When the vehicle becomes available, the tests check
that members are notified in their original joining
order and removed from the waiting list.

## Corresponding tests

weaj1/test/whitebox/symbolic/test_bk7.py