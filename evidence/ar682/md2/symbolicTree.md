# MD2 Licence validity - symbolic execution tree

Symbolic inputs: T licence type, A automatic only, C car transmission,
N name on licence, M account name, D DOB on licence, B account DOB,
P brings physical licence, E expiry date, S rental start, F rental end.

```
checkLicenceValidity(T, A, C, N, M, D, B, P, E, S, F)
|
+-- any input is None ........................................ P1  invalid (missing)
+-- none missing
    +-- D, B, E, S or F not exactly a date ................... P2  invalid (not dates)
    +-- all real dates
        +-- A or P not True/False ............................ P3  invalid (yes/no)
        +-- A, P are True/False
            +-- N or M not text, or blank .................... P4  invalid (names)
            +-- N, M non-blank text
                +-- F < S .................................... P5  invalid (end before start)
                +-- F >= S
                    +-- C not manual/automatic ............... P6  invalid (transmission)
                    +-- C valid
                        +-- T = provisional .................. P7  rejected
                        +-- T != provisional
                            +-- T != full .................... P8  invalid (unknown type)
                            +-- T = full
                                +-- N != M ................... P9  rejected (name)
                                +-- N = M
                                    +-- D != B ............... P10 rejected (DOB)
                                    +-- D = B
                                        +-- P false .......... P11 rejected (not physical)
                                        +-- P true
                                            +-- E < F ........ P12 rejected (expires)
                                            +-- E >= F
                                                +-- A true
                                                |   +-- C = manual . P13 rejected (auto only)
                                                |   +-- C = auto ... P14 automaticCarsOnly
                                                +-- A false ........ P15 approved
```

| Path | Path condition (in addition to the conditions above it) | Chosen input change | Expected |
| --- | --- | --- | --- |
| P1 | some input is None | licenceType = None | invalid |
| P2 | a date input is not exactly a date (text, or a date and time) | accountDob = "2000-05-01"; rentalStart = 20 Dec 2026 08:00 | invalid |
| P3 | A or P is not True/False | autoOnly = "false"; bringsPhysical = 1 | invalid |
| P4 | N or M is not text, or is blank | nameOnLicence = 42; accountName = " " | invalid |
| P5 | F < S | rentalEnd = 1 Dec 2026 | invalid |
| P6 | C not in {manual, automatic} | carTransmission = "x" | invalid |
| P7 | T = provisional | licenceType = "provisional" | rejected |
| P8 | T != full | licenceType = "foreign" | invalid |
| P9 | N != M | accountName = "Different" | rejected |
| P10 | D != B | dobOnLicence = 1 Jan 1999 | rejected |
| P11 | P = false | bringsPhysical = False | rejected |
| P12 | E < F | expiryDate = 1 Dec 2026 | rejected |
| P13 | E >= F AND A AND C = manual | autoOnly = True | rejected |
| P14 | E >= F AND A AND C = automatic | autoOnly = True, carTransmission = "automatic" | automaticCarsOnly |
| P15 | E >= F AND not A | (seed values) | approved |

Name matching ignores case and spaces at the ends. A date and time is not
accepted as a date, because comparing it with a plain date would fail.
Cyclomatic complexity: 19.
