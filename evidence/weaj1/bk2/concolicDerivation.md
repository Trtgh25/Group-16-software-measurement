# BK2 – Concolic testing

## Initial concrete input

| Parameter | Value |
|-----------|-------|
| Current time | 1 January 2027, 10:00 |
| Start time | 2 January 2027, 10:00 |
| End time | 2 January 2027, 11:00 |
| Duration | 60 minutes |
| Expected outcome | Valid booking period |

## Initial execution path

The initial seed satisfies the following conditions.

- Both dates are provided.
- Both dates can be parsed.
- Both dates follow the required format.
- Start time is greater than or equal to the current time.
- End time is greater than the start time.
- Duration is at least 30 minutes.
- Duration does not exceed 7 days.
- Start time is no more than 30 days in advance.

## Condition negation and derived inputs

Alternative inputs were manually derived by reversing individual
conditions while preserving earlier checks. C07 and C08 additionally
verify valid boundary values.

| Test | Condition examined | Input | Expected outcome |
|------|--------------------|-------|------------------|
| C01 | Original seed | 60 minutes tomorrow | Accepted |
| C02 | Advance limit exceeded | 30 days and 1 minute ahead | Rejected |
| C03 | Maximum duration exceeded | 7 days and 1 minute | Rejected |
| C04 | Below minimum duration | 29 minutes | Rejected |
| C05 | End not after start | Zero duration | Rejected |
| C06 | Start before now | 1 minute in the past | Rejected |
| C07 | Valid advance and minimum limits | 30 days ahead, 30 minutes | Accepted |
| C08 | Valid start and maximum limits | Start now, 7 days | Accepted |
| C09 | Incorrect end format | 2027-01-2 11:00 | Rejected |
| C10 | Incorrect start format | 2027-1-02 10:00 | Rejected |
| C11 | End parsing fails | bad | Rejected |
| C12 | Start parsing fails | bad | Rejected |
| C13 | End missing | Empty end | Rejected |
| C14 | Start missing | Empty start | Rejected |
| C15 | Current time omitted | Default clock, past start | Rejected |

## Test implementation

The 14 scenarios are implemented across two test methods in
weaj1/test/whitebox/concolic/test_bk2.py.

Each scenario checks the returned Boolean value and validation
message against the expected outcome.