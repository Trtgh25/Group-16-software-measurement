This analysis was taken from This analysis was derived manually from calcMembershipDiscount.
L: membership level.

T: original time charge.

Q: time charge rounded to two decimal places.

P: discount percentage.

A: discount amount, rounded to two decimal places.

F: final time charge.

Start
|
Is L text?
|-- No  -> ValueError
|-- Yes -> Normalise L
    |
    Is L recognised?
    |-- No  -> ValueError
    |-- Yes
        |
        Is T numeric and not a boolean?
        |-- No  -> ValueError
        |-- Yes -> Convert T to Decimal
            |
            Is T finite?
            |-- No  -> ValueError
            |-- Yes
                |
                Is T negative?
                |-- Yes -> ValueError
                |-- No
                    |
                    Round T to two decimal places to obtain Q
                    Look up P using L
                    Calculate and round A
                    Calculate F = Q - A
                    Return the discount breakdown


Symbolic path conditions

S01   Conditions: L is not text.   Input: L = 123; T = 100.   Outcome: Membership type error.

S02   Conditions: L is text AND normalised L is unrecognised.   Input: L = "platinum"; T = 100.   Outcome: Unknown membership error.

S03   Conditions: L is recognised text AND (T is boolean OR T is non-numeric).   Input: L = "silver"; T = None.   Outcome: Charge type error.

S04   Conditions: L is recognised text AND T is numeric and non-boolean AND T is not finite.   Input: L = "silver"; T = float("inf").   Outcome: Finite-value error.

S05   Conditions: L is recognised text AND T is numeric, non-boolean and finite AND T < 0.   Input: L = "silver"; T = -1.   Outcome: Negative charge error.

S06   Conditions: L is recognised text AND T is numeric, non-boolean and finite AND T ≥ 0.   Input: L = "silver"; T = 100.   Outcome: Q = £100.00; P = 5%; A = £5.00; F = £95.00.


Manual concolic derivations

C01   Starting path: Recognised membership; numeric, non-boolean, finite charge; T ≥ 0.   Seed: L = "silver"; T = 100.   Outcome: Discount £5.00; final charge £95.00.

C02   Derivation: From C01, reverse T ≥ 0 to T < 0 while preserving the recognised membership and numeric, non-boolean, finite charge.   New input: Keep L; T = -1.   Outcome: Negative charge error.

C03   Derivation: From C01, reverse the finite charge check while preserving the recognised membership and numeric, non-boolean charge.   New input: Keep L; T = float("inf").   Outcome: Finite-value error.

C04   Derivation: From C01, make the numeric type check fail while preserving the recognised membership and T being non-boolean.   New input: Keep L; T = None.   Outcome: Charge type error.

C05   Derivation: From C01, reverse the boolean check from false to true while preserving the recognised membership. The remaining part of the OR expression is short-circuited.   New input: Keep L; T = True.   Outcome: Charge type error.

C06   Derivation: From C01, reverse the recognised-membership check while keeping L as text.   New input: L = "platinum"; retain T = 100.   Outcome: Unknown membership error.

C07   Derivation: From C01, reverse the membership text check.   New input: L = 123; retain T = 100.   Outcome: Membership type error.
