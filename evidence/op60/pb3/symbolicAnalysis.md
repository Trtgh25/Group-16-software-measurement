This analysis was derived manually from calcMembershipDiscount.
L   Membership level input.

T   Original time charge.

S   Membership status input. The default is active.

Q   Time charge rounded to two decimal places using ROUND_HALF_UP.

P   Discount percentage.

A   Discount amount, rounded to two decimal places using ROUND_HALF_UP.

F   Final time charge, calculated as Q - A.

Text levels and statuses are trimmed and converted to lowercase before lookup.

Recognised levels: basic = 0%, silver = 5%, gold = 10%.

Recognised statuses: active and suspended.

Suspended memberships receive a 0% discount.

Symbolic tree
Start
|
Is L text?
|-- No  -> Membership type error
|-- Yes -> Normalise L
    |
    Is L recognised?
    |-- No  -> Unknown membership error
    |-- Yes
        |
        Is T numeric and not a boolean?
        |-- No  -> Charge type error
        |-- Yes -> Convert T to Decimal
            |
            Is T finite?
            |-- No  -> Finite-value error
            |-- Yes
                |
                Is T negative?
                |-- Yes -> Negative charge error
                |-- No  -> Round T to obtain Q
                    |
                    Is S text?
                    |-- No  -> Status type error
                    |-- Yes -> Normalise S
                        |
                        Is S recognised?
                        |-- No  -> Unknown status error
                        |-- Yes -> Look up P using L
                            |
                            Is S suspended?
                            |-- Yes -> Set P = 0
                            |-- No  -> Keep the level's P
                            |
                            A = round(Q * P / 100, 2)
                            F = Q - A
                            Return the discount breakdown

symbolic path conditions
S01   Conditions: L is not text.   Input: L = 123; T = 100.   Outcome: Membership type error.

S02   Conditions: L is text AND normalised L is unrecognised.   Input: L = "platinum"; T = 100.   Outcome: Unknown membership error.

S03   Conditions: L is recognised text AND (T is boolean OR T is non-numeric).   Input: L = "silver"; T = None.   Outcome: Charge type error.

S04   Conditions: L is recognised text AND T is numeric and non-boolean AND T is not finite.   Input: L = "silver"; T = float("inf").   Outcome: Finite-value error.

S05   Conditions: L is recognised text AND T is numeric, non-boolean and finite AND T < 0.   Input: L = "silver"; T = -1.   Outcome: Negative charge error.

S06   Conditions: L is recognised text AND T is numeric, non-boolean, finite and non-negative AND S is recognised text AND normalised S = "active".   Input: L = "silver"; T = 100; S = "active".   Outcome: Q = 100.00; P = 5%; A = 5.00; F = 95.00.

S07   Conditions: L is recognised text AND T is numeric, non-boolean, finite and non-negative AND S is not text.   Input: L = "silver"; T = 100; S = None.   Outcome: Status type error.

S08   Conditions: L is recognised text AND T is numeric, non-boolean, finite and non-negative AND S is text AND normalised S is unrecognised.   Input: L = "silver"; T = 100; S = "expired".   Outcome: Unknown status error.

S09   Conditions: L is recognised text AND T is numeric, non-boolean, finite and non-negative AND S is recognised text AND normalised S = "suspended".   Input: L = "silver"; T = 100; S = "suspended".   Outcome: Q = 100.00; P = 0%; A = 0.00; F = 100.00.

Concolic derivations
C01   Seed: L = "silver"; T = 100; S defaults to "active".   Path: Recognised membership; numeric, non-boolean, finite and non-negative charge; recognised text status; suspended check is false.   Outcome: Discount 5.00; final charge 95.00.

C02   Derivation: Reverse T >= 0 to T < 0.   New input: L = "silver"; T = -1; S = "active".   Outcome: Negative charge error.

C03   Derivation: Reverse the finite-charge check while keeping T numeric and non-boolean.   New input: L = "silver"; T = float("inf"); S = "active".   Outcome: Finite-value error.

C04   Derivation: Make the numeric-type check fail while keeping T non-boolean.   New input: L = "silver"; T = None; S = "active".   Outcome: Charge type error.

C05   Derivation: Reverse the boolean check from false to true. The remaining part of the OR expression is short-circuited.   New input: L = "silver"; T = True; S = "active".   Outcome: Charge type error.

C06   Derivation: Reverse the recognised-membership check while keeping L as text.   New input: L = "platinum"; T = 100; S = "active".   Outcome: Unknown membership error.

C07   Derivation: Reverse the membership text check.   New input: L = 123; T = 100; S = "active".   Outcome: Membership type error.

C08   Derivation: Reverse the status text check while preserving the valid membership and charge.   New input: L = "silver"; T = 100; S = None.   Outcome: Status type error.

C09   Derivation: Reverse the recognised-status check while keeping S as text and preserving the valid membership and charge.   New input: L = "silver"; T = 100; S = "expired".   Outcome: Unknown status error.

C10   Derivation: Reverse the suspended-status check from false to true while keeping S recognised text and preserving the valid membership and charge.   New input: L = "silver"; T = 100; S = "suspended".   Outcome: Discount 0.00; final charge 100.00.


