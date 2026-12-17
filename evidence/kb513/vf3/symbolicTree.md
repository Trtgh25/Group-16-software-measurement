# VF3 Change vehicle status - symbolic execution tree

Function: `change_status(current_status, new_status, inspection_done)` in `fleet/change_status.py`

Symbols: C = tidied current status, N = tidied new status, I = inspection_done.

## Tree

```
C not known or N not known ?
├── yes -> P1 invalid
└── no
    C = N ?
    ├── yes -> P2 rejected
    └── no
        C = retired ?
        ├── yes -> P3 rejected
        └── no
            C = in_maintenance and N not in (available, out_of_service) ?
            ├── yes -> P4 rejected
            └── no
                C = booked and N = in_maintenance ?
                ├── yes -> P5 rejected
                └── no
                    C = out_of_service and N = available ?
                    ├── yes
                    │   I is not True ?
                    │   ├── yes -> P6 rejected
                    │   └── no  -> P7 allowed
                    └── no -> P8 allowed
```

## Path conditions

| Path | Path condition | Result |
|------|----------------|--------|
| P1 | C not in STATUSES or N not in STATUSES | invalid |
| P2 | C, N known and C = N | rejected |
| P3 | C != N and C = retired | rejected |
| P4 | C = in_maintenance and N not in (available, out_of_service) | rejected |
| P5 | C = booked and N = in_maintenance | rejected |
| P6 | C = out_of_service and N = available and I is not True | rejected |
| P7 | C = out_of_service and N = available and I is True | allowed |
| P8 | no rejecting condition holds | allowed |

Cyclomatic complexity: 7 `if` decisions + 4 `or`/`and` operators = 11 decisions (the inner inspection `if` is one of the 7), so complexity = 12.

Tests: `testChangeStatusSymbolic.py` has one test per path P1 to P8.
