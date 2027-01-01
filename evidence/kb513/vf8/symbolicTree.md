# VF8 Check MOT and insurance - symbolic execution tree

Function: `check_compliance(vehicle_age_years, mot_expiry, insurance_expiry, today)` in `fleet/check_compliance.py`

Symbols: A = vehicle age, M = MOT expiry, I = insurance expiry, T = today.
N means an MOT is needed (A >= 3). m = days from T to M, i = days from T to I.

## Tree

```
T or I not a date?                         -> P1 invalid
A not a number or A < 0?                   -> P2 invalid
N and M not a date?                        -> P3 invalid
MOT part:   not N                          -> skipped
            N and m < 0                    -> expired
            N and 0 <= m <= 30             -> soon
            N and m > 30                   -> fine
insurance part:  i < 0 -> expired,  0 <= i <= 30 -> soon,  i > 30 -> fine
result: any expired -> blocked, else any soon -> warning, else ok
        (ok with the MOT skipped says "Insurance is in date. MOT check skipped because the vehicle is under 3 years old.")
```

## Path conditions

| Path | MOT part | Insurance part | Result |
|------|----------|----------------|--------|
| P1 | - | T or I not a date | invalid |
| P2 | - | A bad | invalid |
| P3 | N and M not a date | - | invalid |
| P4 | skipped | expired | blocked |
| P5 | skipped | soon | warning |
| P6 | skipped | fine | ok (reason says the MOT check was skipped) |
| P7 | expired | expired | blocked |
| P8 | expired | soon | blocked |
| P9 | expired | fine | blocked |
| P10 | soon | expired | blocked |
| P11 | soon | soon | warning |
| P12 | soon | fine | warning |
| P13 | fine | expired | blocked |
| P14 | fine | soon | warning |
| P15 | fine | fine | ok |

Cyclomatic complexity: 11 `if`/`elif` decisions + 3 `and`/`or` operators = 14 decisions, so complexity = 15.

Tests: `testCheckComplianceSymbolic.py` has P1 to P3 and a loop over P4 to P15.
