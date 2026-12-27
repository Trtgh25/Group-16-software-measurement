# MD7 Additional drivers - symbolic execution tree

Symbolic inputs: Q requested by main renter, S main renter status (MD6),
C current extra drivers, L licence number, V DVLA code, X existing licence
numbers, M main renter licence, T rental started, R driver check results
(MD1 to MD4), K car category. Licence numbers are compared ignoring case and
spaces at the ends. "Passed" means allCars, normalCarsOnly, approved or
automaticCarsOnly; "restricted" means normalCarsOnly or automaticCarsOnly.

```
checkAdditionalDriver(Q, S, C, L, V, X, M, T, R, K)
|
+-- Q or T not True/False ................................... P1  invalid
+-- C not a whole number >= 0 ............................... P2  invalid
+-- X not a list of text, or M blank ........................ P3  invalid
+-- K not normal/special .................................... P4  invalid
+-- R not the four MD1-MD4 results in order ................. P5  invalid
+-- inputs valid
    +-- Q false ............................................. P6  rejected (not main renter)
    +-- Q true
        +-- S not allCars/normalCarsOnly .................... P7  rejected (main renter not approved)
        +-- S approved
            +-- C >= 3 ...................................... P8  rejected (3 drivers already)
            +-- C < 3
                +-- L or V not non-blank text ............... P9  invalid (details missing)
                +-- L and V given
                    +-- L = M or L in X ..................... P10 rejected (already on booking)
                    +-- L new
                        +-- T true .......................... P11 rejected (rental started)
                        +-- T false
                            +-- some R not passed ........... P12 rejected (lists failed checks)
                            +-- all R passed
                                +-- some R restricted AND K = special .. P13 rejected
                                +-- otherwise .......................... P14 approved
```

| Path | Path condition (in addition to the conditions above it) | Chosen input change | Expected |
| --- | --- | --- | --- |
| P1 | Q or T not True/False | Q = None | invalid |
| P2 | C not a whole number >= 0 | C = 2.0 | invalid |
| P3 | X not a list of text, or M blank | M = "  " | invalid |
| P4 | K not normal or special | K = None | invalid |
| P5 | R not four known results in order | R = four "approved" | invalid |
| P6 | Q false | Q = False | rejected |
| P7 | S not approved | S = "rejected" | rejected |
| P8 | C >= 3 | C = 5 | rejected |
| P9 | L or V missing | L = None | invalid |
| P10 | L = M or L in X | L = main renter's licence | rejected |
| P11 | T true | T = True | rejected |
| P12 | some R not passed | years held pending | rejected |
| P13 | some R restricted AND K = special | years held normalCarsOnly, K = special | rejected |
| P14 | no R restricted, or K = normal | (seed values); age normalCarsOnly with a normal car | approved |

A rejected extra driver does not change the main renter's booking. No fees are
worked out here; that belongs to Pricing.
Cyclomatic complexity: 35.
