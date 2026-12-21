# MD6 Overall eligibility summary - symbolic execution tree

Symbolic inputs: R1 age result (MD1), R2 licence result (MD2), R3 years held
result (MD3), R4 points result (MD4), R5 documents result (MD5), K car category.
"Restricted" means normalCarsOnly or automaticCarsOnly.

```
summariseEligibility(R1, R2, R3, R4, R5, K)
|
+-- K not normal/special ......................... P1  invalid (category)
+-- K valid
    +-- some Ri not a known result for its check . P2  invalid (unknown result)
    +-- all Ri known
        +-- some Ri = invalid .................... P3  invalid (bad input in a check)
        +-- no Ri invalid
            +-- some Ri = rejected ............... P4  rejected (every failed reason listed)
            +-- no Ri rejected
                +-- some Ri = pending ............ P5  pending (what is still needed)
                +-- no Ri pending
                    +-- no Ri restricted ......... P6  allCars, can book
                    +-- some Ri restricted
                        +-- K = special .......... P7  normalCarsOnly, cannot book this car
                        +-- K = normal ........... P8  normalCarsOnly, can book
```

| Path | Path condition (in addition to the conditions above it) | Chosen input change | Expected |
| --- | --- | --- | --- |
| P1 | K not in {normal, special} | K = "lorry" | invalid |
| P2 | some Ri not a known result | R1 = "yes" | invalid |
| P3 | some Ri = invalid | R4 = invalid | invalid |
| P4 | some Ri = rejected | R2 = rejected | rejected |
| P5 | some Ri = pending | R3 = pending | pending |
| P6 | no Ri restricted | (seed values) | allCars, canBook |
| P7 | some Ri restricted AND K = special | R2 = automaticCarsOnly, K = special | normalCarsOnly, not canBook |
| P8 | some Ri restricted AND K = normal | R3 = normalCarsOnly | normalCarsOnly, canBook |

Rejected beats pending: there is no point asking for more documents if a check
has already failed. Only a result and reasons are returned; listing available
cars is left to Vehicles and Bookings.
Cyclomatic complexity: 20.
