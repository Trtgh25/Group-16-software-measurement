# VF9 Retire a vehicle - concolic derivation

Function: `can_retire(age_years, mileage, fuel, repair_cost, market_value, status, has_open_bookings)`

Concolic testing starts from one concrete seed input, records the path it takes (the conditions that were true or false), then
negates one condition at a time and solves for a new input that takes the other side. Each new input is a test in
`kb513/test/whitebox/concolic/testCanRetireConcolic.py`.

Symbols: A age, M mileage, F fuel, R repair cost, V market value, S status, B open bookings, L mileage limit.

## Seed (C01)

Seed input: A = 5, M = 50,000, F = petrol, R = 1,000, V = 10,000, S = available, B = False.

Path condition recorded for the seed, in the order the code checks them:

1. A, M and R are good numbers (true)
2. V is a good number and V > 0 (true)
3. B is True or False (true)
4. S = retired (false)
5. B is True (false)
6. F = electric (false, so L = 150,000)
7. A > 12 (false)
8. M > L (false)
9. R * 10 > V * 6 (false: 10,000 > 60,000 is false)
10. any rule true (false)

Outcome: keep.

## Negating one condition at a time

| ID | Condition negated | Solve for a new input | Outcome |
| --- | --- | --- | --- |
| C01 | none (the seed) | A = 5, M = 50,000, R = 1,000, V = 10,000 | keep |
| C02 | 9: R * 10 > V * 6 -> true | R * 10 > 60,000 so R = 7,000 | retire |
| C03 | 8: M > L -> true | M = 160,000 (more than 150,000) | retire |
| C04 | from C03, 6: F = electric -> true | M = 160,000 with F = electric, so L = 200,000 and M > L is false again | keep |
| C05 | 7: A > 12 -> true | A = 13 | retire |
| C06 | 5: B is True -> true | B = True | rejected |
| C07 | 4: S = retired -> true | S = retired | rejected |
| C08 | 3: B is True or False -> false | B = None | invalid |
| C09 | 2: V > 0 -> false | V = 0 | invalid |
| C10 | 2: V is a good number -> false | V = "10000" | invalid |
| C11 | 1: R is a good number -> false | R = -1 | invalid |
| C12 | 1: M is a good number -> false | M = "lots" | invalid |
| C13 | 1: A is a good number -> false | A = None | invalid |
| C14 | from C02, solve condition 9 again at its edge | V = 10,000.15 gives V * 6 = 60,000.90, so R = 6,000.09 makes R * 10 = 60,000.90 (not more, keep) and R = 6,000.10 makes R * 10 = 60,001.00 (more, retire) | keep, then retire |

C14 is the boundary Abbas found. With ordinary floats 6000.09 * 10 and 10000.15 * 6 are not exactly equal, so the
code now works the repair rule out with Decimal.

After C01 to C14 every condition on the seed path has been negated at least once, and every outcome (keep, retire, rejected, invalid) has a test.
