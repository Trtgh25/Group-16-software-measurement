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
(B, P and M are turned into Decimal(str(x)) first, so decimal hours such as 2.26 of 11.3 are compared exactly)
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

Cyclomatic complexity of `calculate_usage`: 6 `if`/`elif` decisions + 3 `or` operators = 9 decisions, so complexity = 10 (this matches the radon report). The helper `_is_good_number` is a separate function with 2 `and` operators, so its own complexity is 3.

Tests: `testCalculateUsageSymbolic.py` has one test per path P1 to P7, and checks the maintenance flag on each level.

Decimal edges (added after review): 2.26 of 11.3 hours is exactly 20% (P7, normal) and 2.25 is P5. 9.04 of 11.3 is exactly 80% (P7, normal) and 9.05 is P6.
