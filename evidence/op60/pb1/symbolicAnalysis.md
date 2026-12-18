Method
This analysis was taken from This analysis was derived manually from calcTimeCharge.
Inputs and Symbols
C: vehicle category.

S: booking start time.

E: booking end time.

D: duration, calculated as E - S.

H: charged hours, rounding the duration up to a whole hour.

R: hourly rate in pence.

K: daily cap in pence.

P: uncapped charge for the hours remaining after complete 24-hour blocks.

Symbolic tree
Start
|
Is C text?
|-- No  -> ValueError
|-- Yes -> Normalise C
    |
    Is C a recognised category?
    |-- No  -> ValueError
    |-- Yes
        |
        Is S a datetime?
        |-- No  -> ValueError
        |-- Yes
            |
            Is E a datetime?
            |-- No  -> ValueError
            |-- Yes
                |
                Calculate D = E - S
                |-- TypeError -> ValueError for incompatible time zones
                |-- Success
                    |
                    Is D <= 0?
                    |-- Yes -> ValueError
                    |-- No
                        |
                        Is D < 1 hour?
                        |-- Yes -> ValueError
                        |-- No
                            |
                            Split D into whole hours and remainder
                            |
                            Is the remainder non-zero?
                            |-- No  -> H = whole hours
                            |   |
                            |   Calculate complete days and P
                            |   |-- P > K  -> Apply cap, return charge
                            |   |-- P <= K -> Keep P, return charge
                            |
                            |-- Yes -> H = whole hours + 1
                                |
                                Calculate complete days and P
                                |-- P > K  -> Apply cap, return charge
                                |-- P <= K -> Keep P, return charge

Symbolic path conditions

S01   Conditions: C is not text.   Input: C = 123; S = 1000; E = 1050.   Outcome: Category type error.

S02   Conditions: C is text AND normalised C is unrecognised.   Input: C = "luxury"; S = 1000; E = 1050.   Outcome: Unknown category error.

S03   Conditions: C is recognised text AND (S is boolean OR S is non-numeric).   Input: C = "economy"; S = None; E = 1050.   Outcome: Start type error.

S04   Conditions: C is recognised text AND S is numeric and non-boolean AND (E is boolean OR E is non-numeric).   Input: C = "economy"; S = 1000; E = None.   Outcome: End type error.

S05   Conditions: C is recognised text AND S/E are numeric and non-boolean AND S is not finite.   Input: C = "economy"; S = float("inf"); E = 1050.   Outcome: Start finite-value error.

S06   Conditions: C is recognised text AND S/E are numeric and non-boolean AND S is finite AND E is not finite.   Input: C = "economy"; S = 1000; E = float("inf").   Outcome: End finite-value error.

S07   Conditions: C is recognised text AND S/E are numeric, non-boolean and finite AND S < 0.   Input: C = "economy"; S = -1; E = 1050.   Outcome: Negative start error.

S08   Conditions: C is recognised text AND S/E are numeric, non-boolean and finite AND S ≥ 0 AND E < 0.   Input: C = "economy"; S = 0; E = -1.   Outcome: Negative end error.

S09   Conditions: C is recognised text AND S/E are numeric, non-boolean and finite AND S ≥ 0 AND E ≥ 0 AND E < S.   Input: C = "economy"; S = 1001; E = 1000.   Outcome: Reversed readings error.

S10   Conditions: C is recognised text AND S/E are numeric, non-boolean and finite AND S ≥ 0 AND E ≥ S AND D < 20.   Input: C = "economy"; S = 1000; E = 1010.   Outcome: M becomes 0; charge £0.00.

S11   Conditions: C is recognised text AND S/E are numeric, non-boolean and finite AND S ≥ 0 AND E ≥ S AND D ≥ 20.   Input: C = "economy"; S = 1000; E = 1050.   Outcome: M = 30; charge £6.00.


Manual concolic derivations

C01   Starting path: Recognised category; numeric, non-boolean, finite readings; 0 ≤ S ≤ E; D ≥ 20.   Seed: C = "economy"; S = 1000; E = 1050.   Outcome: D = 50; M = 30; charge £6.00.

C02   Derivation: From C01, reverse M ≥ 0 to M < 0 while preserving all validation checks. Since M = E − S − 20, choose 0 ≤ E − S < 20.   New input: Keep C/S; E = 1010. D = 10, so initial M = -10.   Outcome: M becomes 0; charge £0.00.

C03   Derivation: From C01, reverse E ≥ S to E < S while keeping both readings numeric, finite and non-negative.   New input: Keep C/S; E = 999, satisfying 0 ≤ E < 1000.   Outcome: Reversed readings error.

C04   Derivation: From C01, reverse E ≥ 0 to E < 0 while preserving the category, type, finite-value and non-negative start checks.   New input: Keep C/S; E = -1.   Outcome: Negative end error.

C05   Derivation: From C01, reverse S ≥ 0 to S < 0 while preserving the category, type and finite-value checks.   New input: Keep C/E; S = -1.   Outcome: Negative start error.

C06   Derivation: From C01, reverse the finite end check while preserving the category, both numeric types and finite start.   New input: Keep C/S; E = float("inf").   Outcome: End finite-value error.

C07   Derivation: From C01, reverse the finite start check while preserving the category and both numeric types.   New input: Keep C/E; S = float("inf").   Outcome: Start finite-value error.

C08   Derivation: From C01, reverse the valid end type check while preserving the category and valid start type.   New input: Keep C/S; E = None.   Outcome: End type error.

C09   Derivation: From C01, reverse the valid start type check while preserving the recognised category.   New input: Keep C/E; S = None.   Outcome: Start type error.

C10   Derivation: From C01, reverse the recognised-category check while keeping C as text.   New input: C = "luxury"; retain seed readings.   Outcome: Unknown category error.

C11   Derivation: From C01, reverse the category text check.   New input: C = 123; retain seed readings.   Outcome: Category type error.

