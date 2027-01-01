# MD9 On-the-day collection check - symbolic execution tree

Symbolic inputs: M person collecting is the main renter, S account status
(MD8), P physical licence shown, I photo ID and proof of address shown,
X drink or drugs suspected, B abusive on the day, R restricted profession.

The six refusal checks are independent: each one adds a reason to the list
rather than returning straight away, so staff see every reason at once. The
tree below shows them as a chain of yes/no checks; every combination with at
least one "yes" ends in refused, which gives 2^6 - 1 = 63 refused leaves.

```
collectionCheck(M, S, P, I, X, B, R)
|
+-- an answer not True/False ......................... P1  invalid
+-- answers valid
    +-- S not active/warning/suspended/banned ........ P2  invalid
    +-- S known
        +-- not M?            -> add reason
        +-- S suspended/banned? -> add reason
        +-- not P?            -> add reason
        +-- not I?            -> add reason
        +-- X?                -> add reason
        +-- B?                -> add reason, reportAbusive = B
        |
        +-- at least one reason ...................... P3-P9  refused (63 leaves)
        +-- no reasons
            +-- R ...................................... P10 cleared, special insurance
            +-- not R .................................. P11 cleared
```

| Path | Path condition (in addition to the conditions above it) | Chosen input | Expected |
| --- | --- | --- | --- |
| P1 | some answer not True/False | R = None | invalid |
| P2 | S not a known status | S = "" | invalid |
| P3 | only not M | M = False | refused, 1 reason |
| P4 | only S blocked | S = "banned" | refused, 1 reason |
| P5 | only not P | P = False | refused, 1 reason |
| P6 | only not I | I = False | refused, 1 reason |
| P7 | only X | X = True | refused, 1 reason |
| P8 | only B | B = True | refused, 1 reason, reportAbusive |
| P9 | all six refusal conditions | every check fails | refused, 6 reasons |
| P10 | no refusal AND R | R = True | cleared, special insurance |
| P11 | no refusal AND not R | (seed values) | cleared |

The other refused leaves (two to five reasons) follow the same branches as
P3-P9 and are covered by the random tests. The "report abusive" flag is
returned rather than saved, so MD8 can use it later.
Cyclomatic complexity: 13.
