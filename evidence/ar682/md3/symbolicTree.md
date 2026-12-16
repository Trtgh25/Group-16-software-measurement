# MD3 Years licence held - symbolic execution tree

Symbolic inputs: A age, I issue date, K car category, T today, V DVLA check code.
Y = whole years between I and T.

```
checkYearsHeld(A, I, K, T, V)
|
+-- A is bool, not int, or outside 0..100 ................ P1  invalid (age)
+-- A whole number 0..100
    +-- T not exactly a date ............................. P2  invalid (today)
    +-- T a date
        +-- K not normal/special ......................... P3  invalid (category)
        +-- K valid
            +-- I is None
            |   +-- V not non-blank text ................. P4  rejected (no date, no code)
            |   +-- V non-blank text ..................... P5  pending (DVLA check)
            +-- I given
                +-- I not exactly a date ................. P6  invalid (issue date)
                +-- I a date
                    +-- I > T ............................ P7  rejected (future)
                    +-- I <= T
                        +-- Y > A - 17 ................... P8  rejected (before 17)
                        +-- Y <= A - 17
                            +-- Y < minimum (2 if A < 25, else 1)
                            |   +-- A < 25 ............... P9  rejected (young driver)
                            |   +-- A >= 25 .............. P10 rejected
                            +-- Y >= minimum
                                +-- Y < 2
                                |   +-- K = special ...... P11 normalCarsOnly (special refused)
                                |   +-- K = normal ....... P12 normalCarsOnly
                                +-- Y >= 2 ............... P13 allCars
```

| Path | Path condition (in addition to the conditions above it) | Chosen input | Expected |
| --- | --- | --- | --- |
| P1 | A not a whole number, or outside 0..100 | A = 30.0; A = 101 | invalid |
| P2 | T not exactly a date (text, or a date and time) | T = "today"; T = 16 Dec 2026 09:00 | invalid |
| P3 | K not in {normal, special} | K = "suv" | invalid |
| P4 | I is None AND V not non-blank text | I = None, V = None; V = " " | rejected |
| P5 | I is None AND V is non-blank text | I = None, V = "C1" | pending |
| P6 | I not exactly a date (number, or a date and time) | I = 20200101; I = 1 Jan 2020 09:00 | invalid |
| P7 | I > T | I = 17 Dec 2026 | rejected |
| P8 | Y > A - 17 | A = 21, I = 1 Jan 2020 (Y = 6) | rejected |
| P9 | A < 25 AND Y < 2 | A = 22, I = 1 Jun 2025 (Y = 1) | rejected |
| P10 | A >= 25 AND Y < 1 | A = 30, I = 1 Jun 2026 (Y = 0) | rejected |
| P11 | Y >= minimum AND Y < 2 AND K = special | A = 30, I = 1 Jun 2025, K = special | normalCarsOnly |
| P12 | Y >= minimum AND Y < 2 AND K = normal | A = 30, I = 1 Jun 2025 | normalCarsOnly |
| P13 | Y >= 2 | A = 30, I = 1 Jan 2020 | allCars |

T is fixed at 16 Dec 2026 in the tests. Cyclomatic complexity: 16.
