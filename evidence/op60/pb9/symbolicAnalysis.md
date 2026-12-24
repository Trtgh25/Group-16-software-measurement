This analysis was taken manually from recordRefund
I   Requested invoice ID, trimmed and uppercased after its text check.

A   Requested refund amount, converted to Decimal after its type check.

R   Refund reason.

P   Paid amount in the original payment record.

H   Sum of the amounts in earlier refund records for this invoice.

N   Number of earlier refund records for this invoice.

E   Whether the invoice’s final settlement file exists.

V   Initial input checks pass: I is non-blank text with the accepted INV- prefix and alphanumeric suffix; A is numeric, non-boolean, finite and greater than zero; R is non-blank text.

W   The settlement file decodes as JSON, contains the required fields and its paid amount converts to Decimal.

Q   The stored invoice ID matches I, the payment status is paid, and P is finite and greater than zero.

|
Input checks, in order
|-- Invalid invoice ID -> ValueError            S01a-S01d
|-- Invalid amount -> ValueError                S01e-S01i
|-- Invalid reason -> ValueError                S01j-S01k
|-- All pass -> V
    |
    Does E hold?
    |-- No -> ValueError                       S02
    |-- Yes
        |
        Does W hold?
        |-- No -> ValueError                   S03a-S03c
        |-- Yes
            |
            Does Q hold?
            |-- No -> ValueError               S04a-S04d
            |-- Yes
                |
                Read refund history
                N = 0: H = 0
                N > 0: add the saved refund amounts into H
                |
                Is A greater than P - H?
                |-- Yes -> ValueError          S05
                |-- No
                    |
                    Does A use whole pence?
                    |-- No -> ValueError       S06
                    |-- Yes
                        |
                        Save and return refund
                        totalRefunded = H + A
                        remainingAmount = P - H - A
                        N = 0 example          S07
                        N = 1 example          S08

S01a   I is not text.   Input: I = None.   Outcome: ValueError.

S01b   I is text but blank after trimming.   Input: I = "   ".   Outcome: ValueError.

S01c   I is non-blank text but lacks the accepted prefix.   Input: I = "BAD".   Outcome: ValueError.

S01d   I has the accepted prefix but a non-alphanumeric suffix.   Input: I = "INV-../bad".   Outcome: ValueError.

S01e   I passes its checks AND A is boolean.   Input: A = True.   Outcome: ValueError.

S01f   I passes its checks AND A is non-boolean but non-numeric.   Input: A = "10.00".   Outcome: ValueError.

S01g   A passes its type check but is not finite.   Input: A = float("nan").   Outcome: ValueError.

S01h   A is numeric, non-boolean and finite AND A = 0.   Input: A = 0.   Outcome: ValueError.

S01i   A is numeric, non-boolean and finite AND A < 0.   Input: A = -1.   Outcome: ValueError.

S01j   I and A pass their checks AND R is not text.   Input: R = None.   Outcome: ValueError.

S01k   I and A pass their checks AND R is text but blank after trimming.   Input: R = "   ".   Outcome: ValueError.

S02   V AND E = False.   Input: I = "INV-" followed by 32 zeroes, with no matching settlement file.   Outcome: No-successful-payment error.

S03a   V AND E AND the file is not valid JSON.   File contents: "invalid json".   Outcome: Invalid-payment-record error.

S03b   V AND E AND the JSON lacks required payment fields.   File contents: {}.   Outcome: Invalid-payment-record error.

S03c   V AND E AND paidAmount cannot be converted to Decimal.   File change: paidAmount = "invalid".   Outcome: Invalid-payment-record error.

S04a   V AND E AND W AND the stored invoice ID differs from I.   File change: invoiceId = "INV-WRONG".   Outcome: Ineligible-payment error.

S04b   V AND E AND W AND IDs match AND status != paid.   File change: status = "declined".   Outcome: Ineligible-payment error.

S04c   V AND E AND W AND IDs match AND status = paid AND P is not finite.   File change: paidAmount = "NaN".   Outcome: Ineligible-payment error.

S04d   V AND E AND W AND IDs match AND status = paid AND P is finite AND P = 0.   File change: paidAmount = "0.00".   Outcome: Ineligible-payment error.

S05   V AND E AND W AND Q AND A > P - H.   State: P = 39.36, N = 1 and H = 10.00.   Input: A = 29.37 > 29.36.   Outcome: Balance-exceeded error; only the earlier refund remains saved.

S06   V AND E AND W AND Q AND A <= P - H AND A does not use whole pence.   State: P = 39.36, N = 0 and H = 0.   Input: A = 1.005.   Outcome: Whole-pence error.

S07   V AND E AND W AND Q AND N = 0 AND H = 0 AND A <= P - H AND A uses whole pence.   Input: P = 39.36 and A = 10.00.   Outcome: amount = 10.00; totalRefunded = 10.00; remainingAmount = 29.36.

S08   V AND E AND W AND Q AND N = 1 AND H = 10.00 AND A = P - H AND A uses whole pence.   Input: P = 39.36 and A = 29.36.   Outcome: amount = 29.36; totalRefunded = 39.36; remainingAmount = 0.00.

C01   Seed: Valid matching paid record; P = 39.36; A = 10.00; R = "Booking adjustment"; E = True; N = 0; H = 0.   Path: V AND W AND Q; A <= P - H; whole pence.   Outcome: totalRefunded = 10.00; remainingAmount = 29.36.

C02   From C01’s starting state, reverse N = 0 to N > 0 by first recording a 10.00 refund.   Keep the target A = 10.00 and P = 39.36.   New state: N = 1 and H = 10.00.   Outcome: totalRefunded = 20.00; remainingAmount = 19.36.

C03   From C02’s state before its target call, reverse A <= P - H while preserving earlier checks.   Keep P = 39.36 and H = 10.00; change A from 10.00 to 29.37.   Outcome: Balance-exceeded error because 29.37 > 29.36.

C04   From C01, reverse the whole-pence condition while keeping A numeric, finite, positive and within the balance.   New input: A = 1.005.   Outcome: Whole-pence error.

C05   From C01, reverse E from True to False while preserving valid input syntax.   New input: I = "INV-" followed by 32 zeroes, with no corresponding settlement file.   Outcome: No-successful-payment error.

C06a   From C01, reverse the invoice ID text check.   New input: I = None.   Outcome: ValueError.

C06b   From C01, reverse the non-blank ID check while preserving text type.   New input: I = "   ".   Outcome: ValueError.

C06c   From C01, reverse the prefix check while preserving non-blank text.   New input: I = "BAD".   Outcome: ValueError.

C06d   From C01, reverse the suffix check while preserving the accepted prefix.   New input: I = "INV-../bad".   Outcome: ValueError.

C06e   From C01, make the boolean-amount guard true.   New input: A = True.   Outcome: ValueError.

C06f   From C01, make the numeric-type check fail while keeping A non-boolean.   New input: A = "10.00".   Outcome: ValueError.

C06g   From C01, reverse the finite-value check while preserving numeric, non-boolean input.   New input: A = float("nan").   Outcome: ValueError.

C06h   From C01, reverse A > 0 to A = 0 while preserving numeric, non-boolean and finite input.   New input: A = 0.   Outcome: ValueError.

C06i   From C01, reverse A > 0 to A < 0 while preserving numeric, non-boolean and finite input.   New input: A = -1.   Outcome: ValueError.

C06j   From C01, reverse the reason text check while preserving valid I and A.   New input: R = None.   Outcome: ValueError.

C06k   From C01, reverse the non-blank reason check while preserving text type.   New input: R = "   ".   Outcome: ValueError.

C07a   From C01, make JSON decoding fail while preserving V and file existence.   File contents: "invalid json".   Outcome: Invalid-payment-record error.

C07b   From C01, make a required-field lookup fail while preserving V and file existence.   File contents: {}.   Outcome: Invalid-payment-record error.

C07c   From C01, make the paid-amount conversion fail while preserving V, file existence and required fields.   File change: paidAmount = "invalid".   Outcome: Invalid-payment-record error.

C08a   From C01, reverse stored invoice ID equality while preserving V, E and W.   File change: invoiceId = "INV-WRONG".   Outcome: Ineligible-payment error.

C08b   From C01, reverse status = paid while preserving V, E, W and matching IDs.   File change: status = "declined".   Outcome: Ineligible-payment error.

C08c   From C01, reverse the finite paid-amount check while preserving matching IDs and status = paid.   File change: paidAmount = "NaN".   Outcome: Ineligible-payment error.

C08d   From C01, reverse P > 0 while preserving matching IDs, status = paid and finite P.   File change: paidAmount = "0.00".   Outcome: Ineligible-payment error.