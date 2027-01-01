# VF9 Retire a vehicle - symbolic execution tree

Function: `can_retire(age_years, mileage, fuel, repair_cost, market_value, status, has_open_bookings)` in `fleet/can_retire.py`

Symbols: A = age, M = mileage, F = fuel, R = repair cost, V = market value, S = status,
B = open bookings flag. L = mileage limit (150000, or 200000 when F is electric).

## Tree

```
A, M or R not a good number?          -> P1 invalid
V not a good number or V <= 0?        -> P2 invalid
B is not True/False?                  -> P3 invalid
S = retired?                          -> P4 rejected
B is True?                            -> P5 rejected
otherwise three rules, each true or false:
  age rule      A > 12
  mileage rule  M > L
  repair rule   R * 10 > V * 6   (repair cost more than 60% of the value, worked out with Decimal so pennies are exact)
  any rule true -> retire (reason lists the rules), none true -> keep
```

## Path conditions

| Path | Age rule | Mileage rule | Repair rule | Result |
|------|----------|--------------|-------------|--------|
| P1 | A, M or R bad | - | - | invalid |
| P2 | V bad or <= 0 | - | - | invalid |
| P3 | B not a bool | - | - | invalid |
| P4 | S = retired | - | - | rejected |
| P5 | B is true | - | - | rejected |
| P6 | false | false | false | keep |
| P7 | false | false | true | retire |
| P8 | false | true | false | retire |
| P9 | false | true | true | retire |
| P10 | true | false | false | retire |
| P11 | true | false | true | retire |
| P12 | true | true | false | retire |
| P13 | true | true | true | retire |

The electric check only changes L (150000 to 200000), so it does not add paths, but it is tested separately.

Cyclomatic complexity: 10 `if` decisions + 3 `and`/`or` operators = 13 decisions, so complexity = 14 (this matches the radon report).

Tests: `testCanRetireSymbolic.py` has P1 to P5 and a loop over P6 to P13.
