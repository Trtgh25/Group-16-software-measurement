# MD8 Account status - symbolic execution tree

Symbolic inputs: L late returns and D damage incidents in the last 12 months,
A abusive behaviour reported, O owes money.

```
getAccountStatus(L, D, A, O)
|
+-- L or D not a whole number .......................... P1  invalid
+-- L, D whole numbers
    +-- L < 0 or D < 0 ................................. P2  invalid (negative)
    +-- L, D >= 0
        +-- A or O not True/False ...................... P3  invalid (yes/no)
        +-- A, O booleans
            +-- A ...................................... P4  banned
            +-- not A
                +-- O .................................. P5  suspended (owes money)
                +-- not O
                    +-- L >= 3 or D >= 3 ............... P6  suspended (3+)
                    +-- L < 3 and D < 3
                        +-- L = 2 and D = 2 ............ P7  suspended (2 and 2)
                        +-- not both 2
                            +-- L = 2 or D = 2 ......... P8  warning
                            +-- L < 2 and D < 2 ........ P9  active
```

| Path | Path condition (in addition to the conditions above it) | Chosen input | Expected |
| --- | --- | --- | --- |
| P1 | L or D not a whole number | L = 2.0 | invalid |
| P2 | L < 0 or D < 0 | D = -1 | invalid |
| P3 | A or O not True/False | O = "yes" | invalid |
| P4 | A | A = True | banned |
| P5 | not A AND O | O = True | suspended |
| P6 | not A AND not O AND (L >= 3 OR D >= 3) | L = 3 | suspended |
| P7 | L < 3 AND D < 3 AND L = 2 AND D = 2 | L = 2, D = 2 | suspended |
| P8 | not both 2 AND (L = 2 OR D = 2) | D = 2 | warning |
| P9 | L < 2 AND D < 2 | L = 1 | active |

Active and Warning can still book; Suspended and Banned cannot. The 12-month
window means old incidents drop off on their own, so there is no separate
time-served rule.
Cyclomatic complexity: 16.
