# MD5 ID and proof of address - symbolic execution tree

Symbolic inputs: T ID type, N ID name, X ID expiry, Q proof type, M proof name,
R proof address, D proof date, C account name, H account address,
E rental end, Y today. Names, addresses and types are compared ignoring case
and extra spaces.

```
checkDocuments(T, N, X, Q, M, R, D, C, H, E, Y)
|
+-- any input is None .............................................. P1  invalid (missing)
+-- none missing
    +-- X, D, E or Y not exactly a date ............................ P2  invalid (dates)
    +-- real dates
        +-- some text input not non-blank text ..................... P3  invalid (text)
        +-- text filled in
            +-- E < Y .............................................. P4  invalid (rental ended)
            +-- E >= Y
                +-- T not passport / national ID card .............. P5  rejected (ID type)
                +-- T accepted
                    +-- X < Y ...................................... P6  rejected (ID expired)
                    +-- X >= Y
                        +-- X < E .................................. P7  rejected (ID expires in rental)
                        +-- X >= E
                            +-- N != C ............................. P8  rejected (ID name)
                            +-- N = C
                                +-- Q not an accepted type ......... P9  rejected (proof type)
                                +-- Q accepted
                                    +-- D > Y ...................... P10 rejected (proof in future)
                                    +-- D <= Y
                                        +-- Y - D > 90 days ........ P11 rejected (proof too old)
                                        +-- Y - D <= 90 days
                                            +-- R != H ............. P12 rejected (address)
                                            +-- R = H
                                                +-- M != C ......... P13 rejected (proof name)
                                                +-- M = C .......... P14 approved
```

| Path | Path condition (in addition to the conditions above it) | Chosen input change | Expected |
| --- | --- | --- | --- |
| P1 | some input is None | idType = None | invalid |
| P2 | a date input is not exactly a date | today = "21/12/2026"; rentalEnd = 28 Dec 2026 10:00 | invalid |
| P3 | a text input is not non-blank text | proofName = 7 | invalid |
| P4 | E < Y | rentalEnd = 1 Jan 2026 | invalid |
| P5 | T not passport or national ID card | idType = "licence" | rejected |
| P6 | X < Y | idExpiry = 1 Jan 2025 | rejected |
| P7 | Y <= X < E | idExpiry = 27 Dec 2026 | rejected |
| P8 | N != C | idName = "X Y" | rejected |
| P9 | Q not accepted | proofType = "payslip" | rejected |
| P10 | D > Y | proofDate = 1 Jan 2027 | rejected |
| P11 | Y - D > 90 days | proofDate = 1 Jun 2026 | rejected |
| P12 | R != H | proofAddress = "Elsewhere" | rejected |
| P13 | M != C | proofName = "Z Z" | rejected |
| P14 | M = C | (seed values) | approved |

Today is fixed at 21 Dec 2026 and the rental ends 28 Dec 2026 in the tests.
"Older than 3 months" is taken as more than 90 days.
Cyclomatic complexity: 19.
