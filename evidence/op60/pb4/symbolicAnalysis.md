This analysis was taken from This analysis was derived manually from calcPromoDiscount.
C: promo code, stripped of surrounding whitespace and converted to uppercase.

T: time charge supplied after any membership discount.

B: booking date.

Q: T rounded to two decimal places using ROUND_HALF_UP.

S: promotion start date.

E: promotion expiry date.

M: minimum eligible time charge.

K: discount type.

V: discount value.

A: discount amount, rounded to two decimal places.

F: final time charge.

Start
|
Is C text?
|-- No  -> ValueError
|-- Yes -> Normalise C
    |
    Is C non-blank?
    |-- No  -> ValueError
    |-- Yes
        |
        Is C recognised?
        |-- No  -> ValueError
        |-- Yes
            |
            Is T numeric and non-boolean?
            |-- No  -> ValueError
            |-- Yes -> Convert T to Decimal
                |
                Is T finite?
                |-- No  -> ValueError
                |-- Yes
                    |
                    Is T non-negative?
                    |-- No  -> ValueError
                    |-- Yes
                        |
                        Is B a date without a time?
                        |-- No  -> ValueError
                        |-- Yes -> Round T to Q and load promotion
                            |
                            Is the promotion active?
                            |-- No  -> ValueError
                            |-- Yes
                                |
                                Is B >= S?
                                |-- No  -> ValueError
                                |-- Yes
                                    |
                                    Is B <= E?
                                    |-- No  -> ValueError
                                    |-- Yes
                                        |
                                        Is Q >= M?
                                        |-- No  -> ValueError
                                        |-- Yes
                                            |
                                            Is K "percent"?
                                            |-- Yes -> A = Q × V / 100
                                            |          Round A
                                            |          F = Q - A
                                            |          Return breakdown
                                            |
                                            |-- No  -> A = V
                                                       Round A
                                                       F = Q - A
                                                       Return breakdown
Symbolic path conditions
S01   Conditions: C is not text.   Input: C = 123; T = 100; B = 18 December 2026.   Outcome: Promo code type error.

S02   Conditions: C is text AND normalised C is empty.   Input: C = " "; T = 100; B = 18 December 2026.   Outcome: Blank code error.

S03   Conditions: C is text AND normalised C is non-empty AND C is unrecognised.   Input: C = "SAVE20"; T = 100; B = 18 December 2026.   Outcome: Unknown code error.

S04   Conditions: C is recognised text AND (T is boolean OR T is non-numeric).   Input: C = "SAVE10"; T = None; B = 18 December 2026.   Outcome: Charge type error.

S05   Conditions: C is recognised text AND T is numeric and non-boolean AND T is not finite.   Input: C = "SAVE10"; T = float("inf"); B = 18 December 2026.   Outcome: Finite-value error.

S06   Conditions: C is recognised text AND T is numeric, non-boolean and finite AND T < 0.   Input: C = "SAVE10"; T = -1; B = 18 December 2026.   Outcome: Negative charge error.

S07   Conditions: C is recognised text AND T is numeric, non-boolean, finite and non-negative AND (B is not a date OR B is a datetime).   Input: C = "SAVE10"; T = 100; B = None.   Outcome: Booking date type error.

S08   Conditions: C is recognised text AND T is numeric, non-boolean, finite and non-negative AND B is a date without a time AND the promotion is inactive.   Input: C = "SAVE10"; T = 100; B = 18 December 2026; temporarily set active to False.   Outcome: Inactive code error.

S09   Conditions: C is recognised text AND T is numeric, non-boolean, finite and non-negative AND B is a date without a time AND the promotion is active AND B < S.   Input: C = "SAVE10"; T = 100; B = 30 November 2026.   Outcome: Promotion has not started error.

S10   Conditions: C is recognised text AND T is numeric, non-boolean, finite and non-negative AND B is a date without a time AND the promotion is active AND B >= S AND B > E.   Input: C = "SAVE10"; T = 100; B = 1 February 2027.   Outcome: Expired promotion error.

S11   Conditions: C is recognised text AND T is numeric, non-boolean, finite and non-negative AND B is a date without a time AND the promotion is active AND S <= B <= E AND Q < M.   Input: C = "SAVE10"; T = Decimal("19.99"); B = 18 December 2026.   Outcome: Minimum charge error.

S12   Conditions: C is recognised text AND T is numeric, non-boolean, finite and non-negative AND B is a date without a time AND the promotion is active AND S <= B <= E AND Q >= M AND K = "percent".   Input: C = "SAVE10"; T = 100; B = 18 December 2026.   Outcome: Discount £10.00; final charge £90.00.

S13   Conditions: C is recognised text AND T is numeric, non-boolean, finite and non-negative AND B is a date without a time AND the promotion is active AND S <= B <= E AND Q >= M AND K is not "percent".   Input: C = "SAVE5"; T = 100; B = 18 December 2026.   Outcome: Fixed discount £5.00; final charge £95.00.

manual concolic derivations
C01   Starting path: Recognised non-blank code; numeric, non-boolean, finite and non-negative charge; valid date type; active promotion; S <= B <= E; Q >= M; K = "percent".   Seed: C = "SAVE10"; T = 100; B = 18 December 2026.   Outcome: Discount £10.00; final charge £90.00.

C02   Derivation: From C01, reverse K = "percent" while preserving all earlier validation and eligibility checks.   New input: C = "SAVE5"; retain T/B. Its configured type is "fixed".   Outcome: Discount £5.00; final charge £95.00.

C03   Derivation: From C01, reverse Q >= M to Q < M while preserving all earlier checks.   New input: Keep C/B; T = Decimal("19.99"), giving Q = £19.99 < £20.00.   Outcome: Minimum charge error.

C04   Derivation: From C01, reverse B <= E to B > E while preserving B >= S and earlier checks.   New input: Keep C/T; B = 1 February 2027, one day after expiry.   Outcome: Expired promotion error.

C05   Derivation: From C01, reverse B >= S to B < S while preserving valid input types and active status.   New input: Keep C/T; B = 30 November 2026, one day before the start date.   Outcome: Promotion has not started error.

C06   Derivation: From C01, reverse active status from True to False while preserving all preceding input validation.   New state: Temporarily set SAVE10's active flag to False; retain seed inputs.   Outcome: Inactive code error. The test restores the original flag afterwards.

C07   Derivation: From C01, make B fail the date type check while preserving code and charge validation.   New input: Keep C/T; B = None.   Outcome: Booking date type error.

C08   Derivation: From C01, make B contain a time. A datetime passes isinstance(B, date), but the second part of the guard rejects it.   New input: Keep C/T; B = datetime(2026, 12, 18, 9, 0).   Outcome: Booking date type error.

C09   Derivation: From C01, reverse T >= 0 to T < 0 while preserving recognised code, numeric type and finiteness.   New input: Keep C/B; T = -1.   Outcome: Negative charge error.

C10   Derivation: From C01, reverse the finite charge check while preserving recognised code and numeric, non-boolean type.   New input: Keep C/B; T = float("inf").   Outcome: Finite-value error.

C11   Derivation: From C01, make numeric type validation fail while keeping T non-boolean and preserving code validation.   New input: Keep C/B; T = None.   Outcome: Charge type error.

C12   Derivation: From C01, reverse the boolean check from false to true while preserving code validation. The remaining part of the OR expression is short-circuited.   New input: Keep C/B; T = True.   Outcome: Charge type error.

C13   Derivation: From C01, reverse the recognised-code check while preserving text type and a non-blank normalised value.   New input: C = "SAVE20"; retain T/B.   Outcome: Unknown code error.

C14   Derivation: From C01, reverse the non-blank check while preserving text type.   New input: C = " "; retain T/B. Normalisation produces an empty string.   Outcome: Blank code error.

C15   Derivation: From C01, reverse the code text check.   New input: C = 123; retain T/B.   Outcome: Promo code type error.