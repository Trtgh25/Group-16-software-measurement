# VF8 Check MOT and insurance - concolic derivation

Function: `check_compliance(vehicle_age_years, mot_expiry, insurance_expiry, today)`

Concolic testing starts from one concrete seed input, records the path it takes (the conditions that were true or false), then
negates one condition at a time and solves for a new input that takes the other side. Each new input is a test in
`kb513/test/whitebox/concolic/testCheckComplianceConcolic.py`.

Symbols: A vehicle age, M MOT expiry, I insurance expiry, T today, m = days from T to M, i = days from T to I.
N means an MOT is needed (A >= 3).

## Seed (C01)

Seed input: A = 5, M = T + 100 days, I = T + 100 days, T = 26 Dec 2026.

Path condition recorded for the seed, in the order the code checks them:

1. T is a date and I is a date (true)
2. A is a number and A >= 0 (true)
3. N: A >= 3 (true, so an MOT is needed)
4. M is a date (true)
5. m < 0 (false), m <= 30 (false): the MOT is fine
6. i < 0 (false), i <= 30 (false): the insurance is fine
7. something expired (false), something soon (false)
8. N is true, so the reason is "MOT and insurance are in date."

Outcome: ok.

## Negating one condition at a time

| ID | Condition negated | Solve for a new input | Outcome |
| --- | --- | --- | --- |
| C01 | none (the seed) | A = 5, m = 100, i = 100 | ok |
| C02 | 6: i <= 30 -> true | keep the seed but i = 10 | warning |
| C03 | from C02, 6: i < 0 -> true | keep the seed but i = -1 | blocked |
| C04 | 5: m <= 30 -> true | keep the seed but m = 10 | warning |
| C05 | from C04, 5: m < 0 -> true | keep the seed but m = -1 | blocked |
| C06 | from C05, 3: A >= 3 -> false | A = 2 with the expired MOT (m = -1), so the MOT is skipped | ok |
| C07 | 4: M is a date -> false | keep the seed but M = None | invalid |
| C08 | 2: A >= 0 -> false | keep the seed but A = -1 | invalid |
| C09 | 2: A is a number -> false | keep the seed but A = "5" | invalid |
| C10 | 1: I is a date -> false | keep the seed but I = "soon" | invalid |
| C11 | 1: T is a date -> false | keep the seed but T = None | invalid |
| C12 | 3: A >= 3 -> false, with fine insurance | A = 2, M = None, i = 100: the MOT is skipped and the reason says so ("Insurance is in date. MOT check skipped because the vehicle is under 3 years old.") | ok |

After C01 to C12 every condition on the seed path has been negated at least once, and every outcome (ok, warning, blocked, invalid) has a test.
