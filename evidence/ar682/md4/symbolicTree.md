# MD4 Penalty points and endorsements - symbolic execution tree

Symbolic inputs: A age, P penalty points, E endorsement codes, V has DVLA check code.

```
checkPointsAndEndorsements(A, P, E, V)
|
+-- A not a whole number 0..100 ............................ P1  invalid (age)
+-- A valid
    +-- V not True/False ................................... P2  invalid (DVLA answer)
    +-- V boolean
        +-- E not a list ................................... P3  invalid (endorsements)
        +-- E a list
            +-- a code is not non-blank text ............... P4  invalid (code)
            +-- all codes valid
                +-- V false ................................ P5  rejected (no DVLA code)
                +-- V true
                    +-- P not a whole number >= 0 .......... P6  rejected (bad points)
                    +-- P valid
                        +-- a code is DR*, DD* or IN10 ..... P7  rejected (serious)
                        +-- no serious code
                            +-- P >= 9 ..................... P8  rejected (9+ points)
                            +-- P < 9
                                +-- A < 25 AND P >= 7 ...... P9  rejected (young, 7+)
                                +-- otherwise
                                    +-- P <= 3 ............. P10 allCars
                                    +-- 4 <= P <= 8 ........ P11 normalCarsOnly
```

| Path | Path condition (in addition to the conditions above it) | Chosen input | Expected |
| --- | --- | --- | --- |
| P1 | A not a whole number from 0 to 100 | A = 20.5 | invalid |
| P2 | V not True/False | V = 1 | invalid |
| P3 | E not a list | E = "DR10" | invalid |
| P4 | some code not non-blank text | E = ["SP30", 5] | invalid |
| P5 | V = false | V = False | rejected |
| P6 | P not a whole number >= 0 | P = "x" | rejected |
| P7 | some code starts DR or DD, or is IN10 | E = ["IN10"] | rejected |
| P8 | P >= 9 | P = 11 | rejected |
| P9 | P < 9 AND A < 25 AND P >= 7 | A = 21, P = 8 | rejected |
| P10 | not (A < 25 AND P >= 7) AND P <= 3 | A = 30, P = 3 | allCars |
| P11 | not (A < 25 AND P >= 7) AND P > 3 | A = 30, P = 8; A = 22, P = 5 | normalCarsOnly |

SP and CD codes only count towards points. The 0-3 / 4-8 bands and the
under-25 rule are our own design; the 9+ limit follows Sixt's terms.
Cyclomatic complexity: 21.
