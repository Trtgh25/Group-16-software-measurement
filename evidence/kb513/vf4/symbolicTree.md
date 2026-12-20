# VF4 Schedule maintenance - symbolic execution tree

Function: `schedule_maintenance(maintenance_date, kind, hours, today, has_booking_clash, vehicles_in_maintenance_that_day)` in `fleet/schedule_maintenance.py`

Symbols: D = maintenance date, T = today, K = kind (tidied), H = hours, V = vehicles already in
maintenance that day, C = booking clash flag, U = urgent repair (K = repair and D = T).

## Tree

```
D or T not a date?
├── yes -> P1 invalid
└── no
    D < T ?
    ├── yes -> P2 invalid
    └── no
        K not service/repair/inspection ?
        ├── yes -> P3 invalid
        └── no
            H not a number or not 1 <= H <= 48 ?
            ├── yes -> P4 invalid
            └── no
                V not a whole number or V < 0 ?
                ├── yes -> P5 invalid
                └── no
                    C and not U ?
                    ├── yes -> P6 rejected
                    └── no
                        V >= 2 ?
                        ├── yes -> P7 rejected
                        └── no -> P8 scheduled
```

## Path conditions

| Path | Path condition | Result |
|------|----------------|--------|
| P1 | D is not a date or T is not a date | invalid |
| P2 | D and T are dates and D < T | invalid |
| P3 | D >= T and K not in (service, repair, inspection) | invalid |
| P4 | K valid and (H is not a number or not 1 <= H <= 48) | invalid |
| P5 | 1 <= H <= 48 and (V is not an int or V < 0) | invalid |
| P6 | V >= 0 and C and not U | rejected |
| P7 | not (C and not U) and V >= 2 | rejected |
| P8 | not (C and not U) and V < 2 | scheduled |

Cyclomatic complexity: 7 `if` decisions + 5 `or`/`and` operators (dates, hours, count, urgent repair, clash) = 12 decisions, so complexity = 13.

Tests: `testScheduleMaintenanceSymbolic.py` has one test per path P1 to P8.
