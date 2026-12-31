# BK4 – View and filter booking history

## Symbolic inputs

| Symbol | Meaning |
|--------|---------|
| M | Member ID |
| F | Selected filters |
| S | Start date filter |
| E | End date filter |
| D | Existing booking date |
| V | Vehicle ID filter |
| B | Booking status filter |

## Symbolic execution tree

### Input validation

```mermaid
flowchart TD
    A[View booking history] --> C{Member ID provided?}
    C -->|No| P1[P1: Missing member]
    C -->|Yes| G{Member ID is a string?}
    G -->|No| P2[P2: Invalid member type]
    G -->|Yes| H{Member exists?}
    H -->|No| P3[P3: Unknown member]
    H -->|Yes| I[Replace absent filters with empty dictionary]
    I --> J{Filters are a dictionary?}
    J -->|No| P4[P4: Invalid filter type]
    J -->|Yes| K{Supported filter keys?}
    K -->|No| P5[P5: Unsupported filter]
    K -->|Yes| L{Supplied dates can be parsed?}
    L -->|No| P6[P6: Invalid date]
    L -->|Yes| N{Exact date format?}
    N -->|No| P7[P7: Incorrect format]
    N -->|Yes| O{Valid date range?}
    O -->|No| P8[P8: Invalid range]
    O -->|Yes| Q{Valid status filter?}
    Q -->|No| P9[P9: Invalid status]
    Q -->|Yes| R{Vehicle filter absent or string?}
    R -->|No| P10[P10: Invalid vehicle type]
    R -->|Yes| T{Vehicle filter absent or known?}
    T -->|No| P11[P11: Unknown vehicle]
    T -->|Yes| U[Process booking records]
```

### Booking filtering

```mermaid
flowchart TD
    A{More bookings?} -->|Yes| B{Correct member?}
    B -->|No| P12[P12: Exclude booking]
    B -->|Yes| C{Before selected start?}
    C -->|Yes| P13[P13: Exclude booking]
    C -->|No| D{After selected end?}
    D -->|Yes| P14[P14: Exclude booking]
    D -->|No| E{Status mismatch?}
    E -->|Yes| P15[P15: Exclude booking]
    E -->|No| F{Vehicle mismatch?}
    F -->|Yes| P16[P16: Exclude booking]
    F -->|No| G[Append booking copy]
    P12 --> A
    P13 --> A
    P14 --> A
    P15 --> A
    P16 --> A
    G --> A
    A -->|No| H{Any matching bookings?}
    H -->|No| I[No bookings found]
    H -->|Yes| J[P17 and P18: Return sorted history]
```

## Path conditions

Each validation path assumes that preceding checks have passed.
The original booking belongs to M001 for V001 on 10 January 2027.

| Path | Condition | Expected outcome |
|------|-----------|------------------|
| P1 | M missing | Member ID required |
| P2 | M is not a string | Member not found |
| P3 | M unknown | Member not found |
| P4 | F is not a dictionary | Invalid filters |
| P5 | F contains unsupported keys | Invalid filters |
| P6 | Date cannot be parsed | Invalid date format |
| P7 | Date format mismatch | Invalid date format |
| P8 | S > E | Invalid date range |
| P9 | B is unsupported | Invalid booking status |
| P10 | V is not a string | Invalid vehicle ID |
| P11 | V is unknown | Invalid vehicle ID |
| P12 | Different booking owner | No bookings found |
| P13 | D < S | No bookings found |
| P14 | D > E | No bookings found |
| P15 | Status mismatch | No bookings found |
| P16 | Vehicle mismatch | No bookings found |
| P17 | All filters match | Matching booking returned |
| P18 | Multiple records without filters | Sorted member history |

## Test implementation

The 18 representative scenarios are implemented across four test
methods in weaj1/test/whitebox/symbolic/test_bk4.py.

The tests examine input validation, booking ownership, date
boundaries, status filtering, vehicle filtering and chronological
ordering.

The final scenario also checks that returned booking records are
copies of the original records.