# VF6 Update vehicle mileage - symbolic execution tree

Function: `update_mileage(vehicle_type, fuel, status, current_reading, new_reading, miles_at_last_service)` in `fleet/update_mileage.py`

Symbols: V = vehicle type, F = fuel, S = status, C = current reading, N = new reading,
L = reading at last service. I = service interval (10000 car, 7500 van or minibus, times 1.5 if F is electric).
R = I - (N - L) = miles left before the limit.

## Tree

```
V not car/van/minibus?                                   -> P1 invalid
C, N or L not a number, or negative?             -> P2 invalid
L > C?                                           -> P3 invalid
S = retired?                                     -> P4 rejected
N < C?                                           -> P5 rejected
otherwise (F electric or not changes I)
  R < 0           -> service needed   (P6 not electric, P9 electric)
  0 <= R <= 500   -> service soon     (P7 not electric, P10 electric)
  R > 500         -> none             (P8 not electric, P11 electric)
```

The "suspicious" flag (N - C > 1000) is calculated as a value and does not add a path.

## Path conditions

| Path | Path condition | Result |
|------|----------------|--------|
| P1 | V not in (car, van, minibus) | invalid |
| P2 | V valid and (C, N or L is not a number, or is negative) | invalid |
| P3 | readings ok and L > C | invalid |
| P4 | L <= C and S = retired | rejected |
| P5 | S != retired and N < C | rejected |
| P6 | N >= C and F != electric and R < 0 | updated, service needed |
| P7 | F != electric and 0 <= R <= 500 | updated, service soon |
| P8 | F != electric and R > 500 | updated, none |
| P9 | F = electric and R < 0 | updated, service needed |
| P10 | F = electric and 0 <= R <= 500 | updated, service soon |
| P11 | F = electric and R > 500 | updated, none |

Cyclomatic complexity: 8 `if`/`elif` decisions + 3 `or`/`and` operators (2 `or` in the readings check, 1 `and` in the helper `_is_good_number`) = 11 decisions, so complexity = 12.

Tests: `testUpdateMileageSymbolic.py` has one test per path P1 to P11.
