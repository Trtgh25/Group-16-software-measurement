# VF10 Fleet usage report - symbolic execution tree

Function: `calculate_usage(status, booked_hours, period_hours, maintenance_hours, days_in_service)` in `fleet/calculate_usage.py`

Symbols: S = status, B = booked hours, P = period hours, M = maintenance hours.
(days_in_service is not used by the acceptance criteria, so it does not appear in any path.)

## Tree

```
S = retired?                              -> P1 skipped
P not a good number or P <= 0?            -> P2 invalid
B not a good number or B > P?             -> P3 invalid
M not a good number or M > P?             -> P4 invalid
B * 100 < 20 * P ?                        -> P5 underused
B * 100 > 80 * P ?                        -> P6 overused
otherwise                                 -> P7 normal
(maintenance flag = M * 100 > 30 * P is calculated as a value on P5, P6 and P7)
```

## Path conditions

| Path | Path condition | Result |
|------|----------------|--------|
| P1 | S = retired | skipped |
| P2 | S != retired and (P not a good number or P <= 0) | invalid |
| P3 | P > 0 and (B not a good number or B > P) | invalid |
| P4 | B ok and (M not a good number or M > P) | invalid |
| P5 | all ok and B * 100 < 20 * P | underused |
| P6 | B * 100 >= 20 * P and B * 100 > 80 * P | overused |
| P7 | 20 * P <= B * 100 <= 80 * P | normal |

Cyclomatic complexity: 6 `if`/`elif` decisions + 4 `and`/`or` operators = 10 decisions, so complexity = 11.

Tests: `testCalculateUsageSymbolic.py` has one test per path P1 to P7, and checks the maintenance flag on each level.
