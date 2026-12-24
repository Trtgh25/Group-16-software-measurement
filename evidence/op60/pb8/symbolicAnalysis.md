This analysis was taken manually from recordPayment. invoices follow pb7s format
I   Invoice ID.

A   Requested payment amount.

T   Total read from the saved invoice.

M   Payment method.

B   Boolean success flag.

E   Whether a final settlement record already exists.

V   Input checks pass: I is non-blank text with the accepted prefix and alphanumeric suffix; A is numeric, non-boolean, finite and non-negative; M is supported; B is boolean.

W   The invoice exists, required fields can be read, the stored ID matches I and the total uses GBP.

symbolic tree
Start
|
Is I non-blank text?
|-- No  -> ValueError                              S01a, S01b
|-- Yes -> Trim and uppercase I
    |
    Does I have the accepted prefix and suffix?
    |-- No  -> ValueError                          S01c, S01d
    |-- Yes
        |
        Is A numeric and non-boolean?
        |-- No  -> ValueError                      S01e, S01f
        |-- Yes -> Convert A to Decimal
            |
            Is A finite and non-negative?
            |-- No  -> ValueError                  S01g, S01h
            |-- Yes
                |
                Is M text?
                |-- No  -> ValueError              S01i
                |-- Yes -> Normalise M
                    |
                    Is M supported?
                    |-- No  -> ValueError          S01j
                    |-- Yes
                        |
                        Is B boolean?
                        |-- No  -> ValueError      S01k
                        |-- Yes -> V holds
                            |
                            Does the invoice exist?
                            |-- No  -> ValueError  S02
                            |-- Yes -> Read fields and parse T
                                |
                                Missing field or invalid number?
                                |-- Yes -> ValueError   S03b, S03c
                                |-- No
                                    |
                                    ID matches and currency is GBP?
                                    |-- No  -> ValueError S03a
                                    |-- Yes -> W holds
                                        |
                                        Does A equal T?
                                        |-- No  -> ValueError S04
                                        |-- Yes
                                            |
                                            Does E hold?
                                            |-- Yes -> ValueError S05
                                            |-- No
                                                |
                                                Is T zero?
                                                |-- Yes -> settled
                                                |          paidAmount = 0
                                                |          method = notRequired
                                                |          S08
                                                |-- No
                                                    |
                                                    Is B True?
                                                    |-- Yes -> paid
                                                    |          paidAmount = T
                                                    |          S06
                                                    |-- No  -> declined
                                                               paidAmount = 0
                                                               S07

Save the resulting payment record and return its details.

S01a   I is not text.   Input: I = None.   Outcome: ValueError.

S01b   I is text but blank after trimming.   Input: I = "   ".   Outcome: ValueError.

S01c   I is non-blank text but lacks the accepted prefix.   Input: I = "BAD".   Outcome: ValueError.

S01d   I has the prefix but its suffix is not alphanumeric.   Input: I = "INV-../bad".   Outcome: ValueError.

S01e   Earlier ID checks pass AND A is boolean.   Input: A = True.   Outcome: ValueError.

S01f   Earlier ID checks pass AND A is non-boolean but non-numeric.   Input: A = "39.36".   Outcome: ValueError.

S01g   A passes its type check but is not finite.   Input: A = float("nan").   Outcome: ValueError.

S01h   A is numeric, non-boolean and finite AND A < 0.   Input: A = -1.   Outcome: ValueError.

S01i   Earlier input checks pass AND M is not text.   Input: M = None.   Outcome: ValueError.

S01j   Earlier input checks pass AND M is text but unsupported.   Input: M = "cash".   Outcome: ValueError.

S01k   Earlier input checks pass AND B is not boolean.   Input: B = "False".   Outcome: ValueError.

S02   V AND the requested invoice file is absent.   Input: I = "INV-" followed by 32 zeroes.   Outcome: Invoice-does-not-exist error.

S03a   V AND the file exists AND required fields and T can be read AND the stored invoice ID differs from I.   Change: Replace the stored ID with another ID.   Outcome: Invalid-invoice error.

S03b   V AND the file exists AND its total cannot be converted to Decimal.   Change: Total due = "GBP invalid".   Outcome: Invalid-invoice error.

S03c   V AND the file exists AND a required field is missing.   Change: Remove Member ID.   Outcome: Invalid-invoice error.

S04   V AND W AND A != T.   Input: A = 1; T remains 39.36.   Outcome: Amount-mismatch error.

S05   V AND W AND A = T AND E = True.   State: Pay once, then repeat the request.   Outcome: Already-settled error.

S06   V AND W AND A = T > 0 AND E = False AND B = True.   Input: M = bankTransfer.   Outcome: paid; paidAmount = GBP 39.36.

S07   V AND W AND A = T > 0 AND E = False AND B = False.   Outcome: declined; paidAmount = GBP 0.00.

S08   V AND W AND A = T = 0 AND E = False.   Input: A zero-total PB7 invoice; B = False.   Outcome: settled; paidAmount = GBP 0.00; method = notRequired.

C01   Seed: Valid invoice totalling GBP 39.36; A = 39.36; M = card; B = True; E = False.   Path: V AND W; A = T > 0; no previous settlement; success flag True.   Outcome: paid; paidAmount = GBP 39.36.

C02   From C01, reverse B from True to False while keeping the matching positive amount and unpaid invoice.   New input: B = False.   Outcome: declined; paidAmount = GBP 0.00.

C03   From C01, reverse T > 0 to T = 0 while preserving A = T.   New inputs: Use a zero-total PB7 invoice and A = 0; keep B = True.   Outcome: settled; paidAmount = GBP 0.00; method = notRequired.

C04   From C01, reverse E from False to True.   New state: Record the successful payment, then repeat the same request.   Outcome: Already-settled error.

C05   From C01, reverse A = T to A != T while keeping the amount numeric, finite and non-negative.   New input: A = 1.   Outcome: Amount-mismatch error.

C06   From C01, reverse invoice-file existence while preserving valid input syntax.   New input: I = "INV-" followed by 32 zeroes, for which no file exists.   Outcome: Invoice-does-not-exist error.

C07a   From C01, reverse the invoice ID text check.   New input: I = None.   Outcome: ValueError.

C07b   From C01, reverse the non-blank ID check while preserving text type.   New input: I = "   ".   Outcome: ValueError.

C07c   From C01, reverse the prefix check while preserving non-blank text.   New input: I = "BAD".   Outcome: ValueError.

C07d   From C01, reverse the suffix check while preserving the accepted prefix.   New input: I = "INV-../bad".   Outcome: ValueError.

C07e   From C01, make the boolean-amount guard true.   New input: A = True.   Outcome: ValueError.

C07f   From C01, make the numeric-type check fail while keeping A non-boolean.   New input: A = "39.36".   Outcome: ValueError.

C07g   From C01, reverse the finite-value check while preserving numeric, non-boolean input.   New input: A = float("nan").   Outcome: ValueError.

C07h   From C01, reverse A >= 0 while preserving numeric, non-boolean and finite input.   New input: A = -1.   Outcome: ValueError.

C07i   From C01, reverse the payment-method text check.   New input: M = None.   Outcome: ValueError.

C07j   From C01, reverse supported-method membership while preserving text type.   New input: M = "cash".   Outcome: ValueError.

C07k   From C01, reverse the success-flag type check.   New input: B = "False".   Outcome: ValueError.

C08a   From C01, reverse stored invoice ID equality while preserving the file, readable fields and numeric GBP total.   File change: Replace its stored ID with another ID.   Outcome: Invalid-invoice error.

C08b   From C01, make the total conversion fail while preserving valid request inputs and file existence.   File change: Total due = "GBP invalid".   Outcome: Invalid-invoice error.

C08c   From C01, make a required-field lookup fail while preserving valid request inputs and file existence.   File change: Remove Member ID.   Outcome: Invalid-invoice error.


