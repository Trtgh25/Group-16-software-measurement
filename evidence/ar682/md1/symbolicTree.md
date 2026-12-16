# MD1 Age eligibility - symbolic execution tree

Input `age` is treated as the symbolic value **A**.

```
checkAgeEligibility(A)
|
+-- A is None ............................................. P1  invalid (missing)
|
+-- A not None
    |
    +-- A is bool OR A not int/float ...................... P2  invalid (not a number)
    |
    +-- A is int/float (not bool)
        |
        +-- A is float AND A not whole .................... P3  invalid (not whole)
        |
        +-- A is a whole number
            |
            +-- A < 0 ..................................... P4  invalid (negative)
            |
            +-- A >= 0
                |
                +-- A > 100 ............................... P5  invalid (not realistic)
                |
                +-- A <= 100
                    |
                    +-- A < 21 ............................ P6  rejected
                    |
                    +-- A >= 21
                        |
                        +-- A <= 24 ....................... P7  normalCarsOnly (21 to 24)
                        |
                        +-- A > 24
                            |
                            +-- A <= 29 ................... P8  normalCarsOnly (under 30)
                            |
                            +-- A > 29 .................... P9  allCars
```

| Path | Path condition | Chosen input | Expected result |
| --- | --- | --- | --- |
| P1 | A is None | None | invalid |
| P2 | A not None AND (A is bool OR A not int/float) | "abc" | invalid |
| P3 | A is a number AND A is float AND A not whole | 40.5 | invalid |
| P4 | A whole AND A < 0 | -1 | invalid |
| P5 | A whole AND A >= 0 AND A > 100 | 101 | invalid |
| P6 | A whole AND 0 <= A <= 100 AND A < 21 | 20 | rejected |
| P7 | A whole AND 21 <= A <= 24 | 21 | normalCarsOnly |
| P8 | A whole AND 25 <= A <= 29 | 29 | normalCarsOnly |
| P9 | A whole AND 30 <= A <= 100 | 30 | allCars |

Cyclomatic complexity: 11 (10 decisions + 1).
