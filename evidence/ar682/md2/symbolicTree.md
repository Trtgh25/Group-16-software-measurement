# MD2 Licence validity - symbolic execution tree

Symbolic inputs: T licence type, A automatic only, C car transmission,
N name on licence, M account name, D DOB on licence, B account DOB,
P brings physical licence, E expiry date, S rental start, F rental end.

```
checkLicenceValidity(T, A, C, N, M, D, B, P, E, S, F)
|
+-- any input is None ...................................... P1  invalid (missing)
+-- none missing
    +-- D, B, E, S or F not a date ......................... P2  invalid (not dates)
    +-- all real dates
        +-- F < S .......................................... P3  invalid (end before start)
        +-- F >= S
            +-- C not manual/automatic ..................... P4  invalid (transmission)
            +-- C valid
                +-- T = provisional ........................ P5  rejected
                +-- T != provisional
                    +-- T != full .......................... P6  invalid (unknown type)
                    +-- T = full
                        +-- N != M ......................... P7  rejected (name)
                        +-- N = M
                            +-- D != B ..................... P8  rejected (DOB)
                            +-- D = B
                                +-- P false ................ P9  rejected (not physical)
                                +-- P true
                                    +-- E < F .............. P10 rejected (expires)
                                    +-- E >= F
                                        +-- A true
                                        |   +-- C = manual . P11 rejected (auto only)
                                        |   +-- C = auto ... P12 automaticCarsOnly
                                        +-- A false ........ P13 approved
```

| Path | Path condition (in addition to the conditions above it) | Chosen input change | Expected |
| --- | --- | --- | --- |
| P1 | some input is None | licenceType = None | invalid |
| P2 | a date input is not a date | accountDob = "2000-05-01" | invalid |
| P3 | F < S | rentalEnd = 1 Dec 2026 | invalid |
| P4 | C not in {manual, automatic} | carTransmission = "x" | invalid |
| P5 | T = provisional | licenceType = "provisional" | rejected |
| P6 | T != full | licenceType = "foreign" | invalid |
| P7 | N != M | accountName = "Different" | rejected |
| P8 | D != B | dobOnLicence = 1 Jan 1999 | rejected |
| P9 | P = false | bringsPhysical = False | rejected |
| P10 | E < F | expiryDate = 1 Dec 2026 | rejected |
| P11 | E >= F AND A AND C = manual | autoOnly = True | rejected |
| P12 | E >= F AND A AND C = automatic | autoOnly = True, carTransmission = "automatic" | automaticCarsOnly |
| P13 | E >= F AND not A | (seed values) | approved |

Name matching ignores case and spaces at the ends. Cyclomatic complexity: 14.
