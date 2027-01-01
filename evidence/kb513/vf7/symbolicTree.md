# VF7 Search and filter the fleet - symbolic execution tree

Function: `search_fleet(fleet, vehicle_type=None, min_seats=None, fuel=None, only_available=False, sort_by=None)` in `fleet/search_fleet.py`

Every filter has a default value, so `search_fleet(fleet)` on its own is allowed and gives every vehicle back (path P9).

Symbols: F = fleet, T = type filter, S = minimum seats, U = fuel filter, A = only-available flag,
O = sort. For one vehicle v, the filters that skip it are: T given and v.type != T,
S given and v.seats < S, U given and v.fuel != U, A and v.status != available.

## Tree

```
F is not a list?                                  -> P1 invalid
S given and (S not a whole number or S < 1)?      -> P2 invalid
O given and O not seats/price/mileage?            -> P3 invalid
loop over each vehicle v in F:
  F empty                                         -> P4 (then "none")
  v.type != T          -> skipped (P5)
  v.seats < S          -> skipped (P6)
  v.fuel != U          -> skipped (P7)
  A and not available  -> skipped (P8)
  otherwise            -> kept
after the loop:
  nothing kept         -> "none"
  something kept, O not given  -> P9 found
  something kept, O given      -> P10 found (sorted)
```

## Path conditions

| Path | Path condition | Result |
|------|----------------|--------|
| P1 | F is not a list | invalid |
| P2 | S given and (S is not an int or S < 1) | invalid |
| P3 | O given and O not in (seats, price, mileage) | invalid |
| P4 | input valid and F is empty | none |
| P5 | one vehicle, T given and v.type != T | none |
| P6 | one vehicle, type ok, S given and v.seats < S | none |
| P7 | one vehicle, type and seats ok, U given and v.fuel != U | none |
| P8 | one vehicle, others ok, A and v.status != available | none |
| P9 | one vehicle kept and O not given | found |
| P10 | one vehicle kept and O given | found (sorted) |
| P11 | two vehicles, the first skipped and the second kept (the loop runs twice) | found |

Cyclomatic complexity: 10 `if`/`for` decisions + 7 `and`/`or` operators = 17 decisions, so complexity = 18.

Tests: `testSearchFleetSymbolic.py` has one test per path P1 to P11.
