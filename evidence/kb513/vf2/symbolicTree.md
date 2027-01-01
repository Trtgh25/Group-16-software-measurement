# VF2 Check vehicle availability - symbolic execution tree

Function: `is_available(status, start, end, bookings, maintenance_slots)` in `fleet/is_available.py`

Symbols: A = status, S = start, E = end, B = bookings (bs, be), M = maintenance slots (ms, me),
H = hours between S and E, G = 1 hour cleaning gap.

## Tree

```
is S or E not a date and time?
├── yes -> P1 invalid
└── no
    E <= S ?
    ├── yes -> P2 invalid
    └── no
        H < 1 or H > 72 ?
        ├── yes -> P3 invalid
        └── no
            tidy(A) != "available" ?
            ├── yes -> P4 unavailable
            └── no
                any booking with S < be + G and E + G > bs ?
                ├── yes -> P5 unavailable (booking clash)
                └── no
                    any slot with S < me and E > ms ?
                    ├── yes -> P6 unavailable (maintenance clash)
                    └── no -> P7 available
```

## Path conditions

| Path | Path condition | Result |
|------|----------------|--------|
| P1 | S or E is not a date and time | invalid |
| P2 | S and E valid and E <= S | invalid |
| P3 | E > S and (H < 1 or H > 72) | invalid |
| P4 | 1 <= H <= 72 and tidy(A) != available | unavailable |
| P5 | tidy(A) = available and exists booking: S < be + G and E + G > bs | unavailable |
| P6 | no booking clash and exists slot: S < me and E > ms | unavailable |
| P7 | no booking clash and no slot clash | available |

Cyclomatic complexity: 9 `if`/`for` decisions + 3 extra from `or`/`and` (type check, hours check, booking clash, slot clash = 4 operators, counted with the ifs) = 12 decisions, so complexity = 13.

Tests: `testIsAvailableSymbolic.py` has one test per path P1 to P7.
