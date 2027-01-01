This analysis was taken manually from creatInvoice

Calls to PB1-6 use the already existing validation which is covered by separate analyses.

B   Booking ID.

M   Member ID.

S   Booking status, normalised to completed, cancelled or noshow after its text check.

D   Booking date.

I   Invoice output directory.

P   Promotional code, or None.

T   Booking start time.

E   Booking end time.

R   Actual return time, or None.

C   Cancellation/no-show recording time, or None.

A   Actual booking duration R - T, recalculated using UTC for aware times.

U   Time charge after membership and promotional discounts.

X   Mileage charge billed.

L   Late-return fee billed.

K   Cancellation/no-show fee billed.

F   Total due: billed time charge + X + L + K.

V   Common invoice checks passed: B/M are non-blank, single-line text; S is recognised text; D is a date without a time; I is a string or Path, and any string directory is non-blank.

W   PB1 time pricing and PB3 membership calculations succeed. If P is supplied, PB4 also succeeds.

symbolic execution trees
common validation
Start
|
Is B non-empty text?
|-- No  -> ValueError: booking ID type/blank             S01, S02
|-- Yes -> Trim B
    |
    Does B contain a newline or carriage return?
    |-- Yes -> ValueError: booking ID line break          S03
    |-- No
        |
        Is M non-empty text?
        |-- No  -> ValueError: member ID type/blank       S04, S05
        |-- Yes -> Trim M
            |
            Does M contain a newline or carriage return?
            |-- Yes -> ValueError: member ID line break  S06
            |-- No
                |
                Is S text?
                |-- No  -> ValueError: status type       S07
                |-- Yes -> Trim and lowercase S
                    |
                    Is S recognised?
                    |-- No  -> ValueError: unknown status S08
                    |-- Yes
                        |
                        Is D a date without a time?
                        |-- No  -> ValueError: date type S09, S10
                        |-- Yes
                            |
                            Is I a string or Path?
                            |-- No  -> ValueError        S11
                            |-- Yes
                                |
                                Is I a blank string?
                                |-- Yes -> ValueError    S12
                                |-- No  -> V holds
                                           Continue to pricing
pricing and promotion
Calculate PB1 time charge
|-- Validation error -> Propagate error
|-- Success -> Apply PB3 membership discount
    |-- Validation error -> Propagate error
    |-- Success
        |
        Is P supplied?
        |-- No  -> U = membership-adjusted time charge
        |          Continue to invoice status
        |
        |-- Yes -> Apply PB4 to membership-adjusted time charge
                   |-- Validation error -> Propagate error
                   |-- Success -> U = promotional-adjusted time charge
                                  Continue to invoice status
invoice status
V and W hold
|
Is S completed?
|
|-- Yes
|   |
|   Is C supplied?
|   |-- Yes -> ValueError: contradictory cancellation    S13
|   |-- No
|       |
|       Calculate PB2 mileage and PB6 late fee
|       |-- Validation error -> Propagate error
|       |-- Success
|           |
|           Is T time-zone aware?
|           |-- No  -> A = R - T
|           |-- Yes -> A = UTC(R) - UTC(T)
|           |
|           For either duration calculation:
|           Is A < 0?
|           |-- Yes -> ValueError: return before start   S14
|           |-- No  -> Bill U, mileage and late fee
|                      K = 0
|                      Continue to saving               S16, S17, S20
|
|-- No
    |
    Is R supplied?
    |-- Yes -> ValueError: contradictory return          S15
    |-- No
        |
        Call PB5 with noShow = (S == noshow)
        |-- Validation error -> Propagate error
        |-- Success
            |
            S cancelled -> K = cancellation fee         S18
            S noshow    -> K = no-show fee              S19
            |
            Billed time charge = 0
            X = 0; L = 0
            Continue to saving
saving
Calculate F from the billed charges
Generate invoice ID and issue date
Build the itemised text
Create the output directory if needed
Create a new invoice file using exclusive mode
|-- File-system error -> Propagate error
|-- Success -> Write the invoice and return its details

Baseline inputs: B = BK001; M = M001; S = completed; D = 20 December 2026; T = 23 December 2026 at 09:00; E = T + 10 hours; R = E + 16 minutes; C = None; economy vehicle; silver membership; P = SAVE10; I = the test’s temporary directory as a string. Times are naive unless changed.

S01   Conditions: B is not text.   Input: B = None.   Outcome: Booking ID type error.

S02   Conditions: B is text AND B.strip() is empty.   Input: B = "   ".   Outcome: Blank booking ID error.

S03   Conditions: B is non-blank text AND trimmed B contains a newline or carriage return.   Inputs: B = "BK\n001"; B = "BK\r001".   Outcome: Booking ID line-break error.

S04   Conditions: Booking ID checks pass AND M is not text.   Input: M = None.   Outcome: Member ID type error.

S05   Conditions: Booking ID checks pass AND M is text AND M.strip() is empty.   Input: M = "   ".   Outcome: Blank member ID error.

S06   Conditions: Booking ID checks pass AND M is non-blank text AND trimmed M contains a newline or carriage return.   Inputs: M = "M\n001"; M = "M\r001".   Outcome: Member ID line-break error.

S07   Conditions: Identity checks pass AND S is not text.   Input: S = None.   Outcome: Status type error.

S08   Conditions: Identity checks pass AND S is text AND normalised S is unrecognised.   Input: S = "active".   Outcome: Unknown status error.

S09   Conditions: Identity/status checks pass AND D is not a date.   Input: D = None.   Outcome: Booking date type error.

S10   Conditions: Identity/status checks pass AND D is a datetime, which is rejected even though it is also an instance of date.   Input: D = datetime(2026, 12, 20).   Outcome: Booking date type error.

S11   Conditions: Identity/status/date checks pass AND I is neither a string nor a Path.   Input: I = None.   Outcome: Directory type error.

S12   Conditions: Identity/status/date checks pass AND I is a string AND I.strip() is empty.   Input: I = "   ".   Outcome: Blank directory error.

S13   Conditions: V AND W AND S = completed AND C is not None.   Input: C = T.   Outcome: Completed booking cannot have a cancellation time.

S14   Conditions: V AND W AND S = completed AND C = None AND mileage/late-fee inputs are valid AND T/R are naive AND A < 0.   Input: R = T - 1 second.   Outcome: Return-before-start error.

S15   Conditions: V AND W AND S = cancelled AND R is not None.   Inputs: S = cancelled; C = T; retain the baseline R.   Outcome: Cancelled booking cannot have a return time.

S16   Conditions: V AND W AND P is supplied AND S = completed AND C = None AND mileage/late-fee inputs are valid AND T/R are naive AND A >= 0.   Input: Baseline.   Outcome: U = GBP 27.36; X = GBP 6.00; L = GBP 6.00; K = GBP 0.00; F = GBP 39.36. Invoice saved.

S17   Conditions: V AND W AND I is a Path AND P = None AND S = completed AND C = None AND mileage/late-fee inputs are valid AND T/R are naive AND A >= 0.   Inputs: P = None; I = Path(temporary directory).   Outcome: U = GBP 30.40; X = GBP 6.00; L = GBP 6.00; F = GBP 42.40. Invoice saved.

S18   Conditions: V AND W AND S = cancelled AND R = None AND C is valid and 12 hours before T.   Inputs: S = cancelled; R = None; C = T - 12 hours.   Outcome: Only K is billed; K = F = GBP 6.84. Invoice saved.

S19   Conditions: V AND W AND S = noshow AND R = None AND C = T.   Inputs: S = noshow; R = None; C = T.   Outcome: Only K is billed; K = F = GBP 27.36. Invoice saved.

S20   Conditions: V AND W AND S = completed AND C = None AND mileage/late-fee inputs are valid AND the times are compatible and aware AND A >= 0.   Inputs: T = 23 December 2026 at 09:00 UTC+02:00; E = 19:00 UTC+02:00; R = 17:16 UTC.   Outcome: UTC-normalised actual duration = 10 hours 16 minutes; late return = 16 minutes; F = GBP 39.36. Invoice saved.

C01   Seed path: V AND W; I is a non-blank string; P is supplied; S = completed; C = None; mileage/return inputs are valid; times are naive; A >= 0.   Seed: Baseline inputs.   Outcome: U = GBP 27.36; X = GBP 6.00; L = GBP 6.00; F = GBP 39.36. Invoice saved.

C02   Derivation: From C01, reverse P being supplied while preserving earlier validation and the completed-booking inputs.   New input: P = None.   Outcome: Promo discount = GBP 0.00; U = GBP 30.40; F = GBP 42.40.

C03   Derivation: From C01, reverse S == completed while preserving recognised status, common validation and the pricing checks. Choose later inputs satisfying the cancellation path.   New inputs: S = cancelled; R = None; C = T.   Outcome: PB5 charges 100% at the start time; only K is billed; F = GBP 27.36.

C04   Derivation: From C03, reverse the S == noshow comparison passed to PB5 from false to true. Preserve recognised status, the non-completed path, R = None and C = T.   New input: S = noshow.   Outcome: Valid no-show; F = GBP 27.36; saved status is No-show.

C05   Derivation: From C01, reverse the start-time awareness decision while preserving compatible times, elapsed duration and earlier invoice-level checks.   New inputs: Give T, E and R UTC time-zone information.   Outcome: UTC duration calculation runs; F = GBP 39.36.

C06   Derivation: From C01, reverse A >= 0 to A < 0 while preserving V, W, the completed status, C = None and valid mileage/return types. PB6 accepts the early return with no late fee.   New input: R = T - 1 second.   Outcome: The invoice’s return-before-start check raises ValueError.

C07   Derivation: From C01, reverse C = None to C being supplied while preserving common validation, pricing checks and completed status.   New input: C = T.   Outcome: Contradictory cancellation-time error.

C08   Derivation: From C03, reverse R = None to R being supplied while preserving common validation, pricing checks and cancelled status.   New input: R = E + 16 minutes.   Outcome: Contradictory return-time error.

C09   Derivation: From C01, reverse the directory’s non-blank condition while preserving its string type and all preceding checks.   New input: I = "   ".   Outcome: Blank directory error.

C10   Derivation: From C01, reverse the allowed directory type check while preserving identity, status and date checks.   New input: I = None.   Outcome: Directory type error.

C11   Derivation: From C01, reverse the datetime-rejection part of the date guard while preserving isinstance(D, date) and earlier identity/status checks.   New input: D = datetime(2026, 12, 20).   Outcome: Booking date type error.

C12   Derivation: From C01, reverse the date-instance check while preserving earlier identity/status checks.   New input: D = None.   Outcome: Booking date type error.

C13   Derivation: From C01, reverse recognised-status membership while preserving text type and valid IDs.   New input: S = "active".   Outcome: Unknown status error.

C14   Derivation: From C01, reverse the status text check while preserving valid IDs.   New input: S = None.   Outcome: Status type error.

C15   Derivation: From C01, make the member ID line-break guard true while preserving valid booking ID checks and non-blank member text.   New input: M = "M\n001".   Outcome: Member ID line-break error.

C16   Derivation: From C01, make the member ID blank check true while preserving text type and valid booking ID checks.   New input: M = "   ".   Outcome: Blank member ID error.

C17   Derivation: From C01, reverse the member text check while preserving valid booking ID checks.   New input: M = None.   Outcome: Member ID type error.

C18   Derivation: From C01, make the booking ID line-break guard true while preserving non-blank booking text.   New input: B = "BK\n001".   Outcome: Booking ID line-break error.

C19   Derivation: From C01, make the booking ID blank check true while preserving text type.   New input: B = "   ".   Outcome: Blank booking ID error.

C20   Derivation: From C01, reverse the booking ID text check.   New input: B = None.   Outcome: Booking ID type error.

C21   Derivation: From C01, reverse isinstance(I, str) from true to false while preserving the earlier allowed-type check. The blank-directory AND expression short-circuits.   New input: I = Path(the same temporary directory).   Outcome: Valid Path input; F = GBP 39.36; invoice saved.