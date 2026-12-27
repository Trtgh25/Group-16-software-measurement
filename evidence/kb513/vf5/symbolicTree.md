# VF5 Check if maintenance is due - symbolic execution tree

Function: `maintenance_due(vehicle_type, fuel, miles_since_service, last_service_date, today)` in `fleet/maintenance_due.py`

Symbols: V = vehicle type, F = fuel, M = miles since service, L = last service date, T = today.
I = service interval (10000 car, 7500 van or minibus, times 1.5 if F is electric).
O = M - I (miles over the limit). Q = days past the due date, where due date = L + 365 days.

## Tree

```
V not car/van/minibus?                        -> P1 invalid
M not a number or M < 0?              -> P2 invalid
L or T not a date, or L > T?          -> P3 invalid
otherwise
  mileage level (from O):
    O > 2000        -> critical (3)
    0 < O <= 2000   -> overdue  (2)
    -500 <= O <= 0  -> due soon (1)
    O < -500        -> OK       (0)
  time level (from Q):
    Q > 0           -> overdue  (2)
    -14 <= Q <= 0   -> due soon (1)
    Q < -14         -> OK       (0)
  result = the worse of the two levels
```

## Path conditions

| Path | Mileage part | Time part | Result |
|------|--------------|-----------|--------|
| P1 | V not car/van/minibus | - | invalid |
| P2 | V valid, M not a number or M < 0 | - | invalid |
| P3 | M ok, dates bad or L > T | - | invalid |
| P4 | A: O < -500 | x: Q < -14 | OK |
| P5 | A: O < -500 | y: -14 <= Q <= 0 | due soon |
| P6 | A: O < -500 | z: Q > 0 | overdue |
| P7 | B: -500 <= O <= 0 | x | due soon |
| P8 | B | y | due soon |
| P9 | B | z | overdue |
| P10 | C: 0 < O <= 2000 | x | overdue |
| P11 | C | y | overdue |
| P12 | C | z | overdue |
| P13 | D: O > 2000 | x | critical |
| P14 | D | y | critical |
| P15 | D | z | critical |

The electric check only changes the number I, so it does not add new paths, but it is tested separately.

Cyclomatic complexity: 9 `if`/`elif` decisions (3 checks, the electric check, 3 for mileage, 2 for time) + 3 `or` operators = 12 decisions, so complexity = 13.

Tests: `testMaintenanceDueSymbolic.py` has P1 to P3 and a loop over P4 to P15.
