This analysis was taken from This analysis was derived manually from calcCancelFee.
T: final time charge supplied after membership and promotional discounts.

S: booking start time.

C: cancellation time or the time a no-show is recorded.

N: boolean no-show flag.

D: notice period, calculated as S − C.

Q: T rounded to two decimal places using ROUND_HALF_UP.

P: fee percentage.

F: fee amount, rounded to two decimal places.
D is positive before starting, 0 at start and negative after
Start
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
            Is S a datetime?
            |-- No  -> ValueError
            |-- Yes
                |
                Is C a datetime?
                |-- No  -> ValueError
                |-- Yes
                    |
                    Is N a boolean?
                    |-- No  -> ValueError
                    |-- Yes
                        |
                        Calculate D = S - C
                        |-- TypeError -> Time-zone compatibility error
                        |-- Success
                            |
                            Is S time-zone aware?
                            |-- Yes -> Recalculate D using UTC
                            |          Continue at A
                            |
                            |-- No  -> Keep D
                                       Continue at A
fee selection A
A
|
Is N true AND D > 0?
|-- Yes -> ValueError: no-show before start
|-- No  -> Round T to Q
    |
    Is N true?
    |-- Yes -> P = 100
    |-- No
        |
        Is D >= 24 hours?
        |-- Yes -> P = 0
        |-- No
            |
            Is D >= 2 hours?
            |-- Yes -> P = 25
            |-- No
                |
                Is D > 0?
                |-- Yes -> P = 50
                |-- No  -> P = 100

For every successful fee-selection path:
Calculate F = Q × P / 100
Round F to two decimal places
Return the breakdown

S01   Conditions: T is boolean or non-numeric.   Input change: T = None.   Outcome: Charge type error.

S02   Conditions: T is numeric and non-boolean AND T is not finite.   Input change: T = float("inf").   Outcome: Finite-value error.

S03   Conditions: T is numeric, non-boolean and finite AND T < 0.   Input change: T = -1.   Outcome: Negative charge error.

S04   Conditions: T is numeric, non-boolean, finite and non-negative AND S is not a datetime.   Input change: S = None.   Outcome: Start type error.

S05   Conditions: T is numeric, non-boolean, finite and non-negative AND S is a datetime AND C is not a datetime.   Input change: C = None.   Outcome: Cancellation type error.

S06   Conditions: T is numeric, non-boolean, finite and non-negative AND S/C are datetimes AND N is not a boolean.   Input change: N = "False".   Outcome: No-show flag type error.

S07   Conditions: T is numeric, non-boolean, finite and non-negative AND S/C are datetimes AND N is boolean AND the times have incompatible time-zone awareness.   Input change: Give C UTC time-zone information while S remains naive.   Outcome: Time-zone compatibility error.

S08   Conditions: T is numeric, non-boolean, finite and non-negative AND S/C are naive datetimes AND N = True AND D > 0.   Input change: N = True, retaining D = 12 hours.   Outcome: No-show before start error.

S09   Conditions: T is numeric, non-boolean, finite and non-negative AND S/C are naive datetimes AND N = False AND D >= 24 hours.   Input change: C = S − 48 hours.   Outcome: P = 0; F = £0.00.

S10   Conditions: T is numeric, non-boolean, finite and non-negative AND S/C are naive datetimes AND N = False AND 2 hours <= D < 24 hours.   Input: Default inputs, giving D = 12 hours.   Outcome: P = 25; F = £25.00.


C01   Starting path: Valid charge, datetime inputs and boolean flag; compatible naive times; N = False; D < 24 hours; D >= 2 hours.   Seed: T = 100; S = 20 December 2026 at 09:00; C = S − 12 hours; N = False.   Outcome: P = 25; F = £25.00.

C02   Derivation: From C01, reverse D >= 2 hours to D < 2 hours while preserving N = False, D < 24 hours and earlier validation.   New input: C = S − 1 hour, giving D = 1 hour.   Outcome: P = 50; F = £50.00.

C03   Derivation: From C02, reverse D > 0 to D <= 0 while preserving N = False and D < 2 hours.   New input: C = S, giving D = 0.   Outcome: P = 100; F = £100.00.

C04   Derivation: From C01, reverse D < 24 hours to D >= 24 hours while preserving N = False and earlier validation.   New input: C = S − 48 hours.   Outcome: P = 0; F = £0.00.

C05   Derivation: From C03, reverse N from False to True while keeping D = 0. The earlier condition N AND D > 0 remains false.   New input: N = True; C = S.   Outcome: Valid no-show; P = 100; F = £100.00.

C06   Derivation: From C05, reverse the earlier no-show eligibility condition from false to true by making D > 0 while keeping N = True.   New input: C = S − 12 hours.   Outcome: No-show before start error.

C07   Derivation: From C01, reverse the time-zone awareness decision while preserving compatible datetime inputs and D = 12 hours.   New inputs: Give both S and C UTC time-zone information.   Outcome: UTC normalisation runs; P = 25; F = £25.00.

C08   Derivation: From C07, make time subtraction fail while preserving datetime types and earlier validation.   New input: Remove time-zone information from C while S remains UTC-aware.   Outcome: Time-zone compatibility error.

C09   Derivation: From C01, reverse the boolean flag type check while preserving charge and datetime validation.   New input: N = "False".   Outcome: No-show flag type error.

C10   Derivation: From C01, reverse the cancellation datetime check while preserving valid charge and start time.   New input: C = None.   Outcome: Cancellation type error.

C11   Derivation: From C01, reverse the start datetime check while preserving charge validation.   New input: S = None.   Outcome: Start type error.

C12   Derivation: From C01, reverse T >= 0 to T < 0 while preserving numeric, non-boolean and finite input.   New input: T = -1.   Outcome: Negative charge error.

C13   Derivation: From C01, reverse the finite charge check while preserving numeric, non-boolean input.   New input: T = float("inf").   Outcome: Finite-value error.

C14   Derivation: From C01, make numeric type validation fail while keeping T non-boolean.   New input: T = None.   Outcome: Charge type error.

C15   Derivation: From C01, reverse the boolean charge check from false to true. The remaining part of the OR expression is short-circuited.   New input: T = True.   Outcome: Charge type error.