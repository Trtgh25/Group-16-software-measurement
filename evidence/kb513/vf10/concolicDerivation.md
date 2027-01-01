# VF10 Fleet usage report - concolic derivation

Function: `calculate_usage(status, booked_hours, period_hours, maintenance_hours, days_in_service)`

Concolic testing starts from one concrete seed input, records the path it takes (the conditions that were true or false), then
negates one condition at a time and solves for a new input that takes the other side. Each new input is a test in
`kb513/test/whitebox/concolic/testCalculateUsageConcolic.py`.

Symbols: S status, B booked hours, P period hours, M maintenance hours.

## Seed (C01)

Seed input: S = available, B = 50, P = 100, M = 0.

Path condition recorded for the seed, in the order the code checks them:

1. S = retired (false)
2. P is a good number and P > 0 (true)
3. B is a good number and B <= P (true)
4. M is a good number and M <= P (true)
5. B * 100 < 20 * P (false: 5,000 < 2,000 is false)
6. B * 100 > 80 * P (false: 5,000 > 8,000 is false)

Outcome: normal.

## Negating one condition at a time

| ID | Condition negated | Solve for a new input | Outcome |
| --- | --- | --- | --- |
| C01 | none (the seed) | B = 50, P = 100, M = 0 | normal |
| C02 | 5: B * 100 < 20 * P -> true | B * 100 < 2,000 so B = 10 | underused |
| C03 | 6: B * 100 > 80 * P -> true | B * 100 > 8,000 so B = 90 | overused |
| C04 | 4: M <= P -> false | M = 150 | invalid |
| C05 | 4: M is a good number -> false | M = -1 | invalid |
| C06 | 3: B <= P -> false | B = 150 | invalid |
| C07 | 3: B is a good number -> false | B = "50" | invalid |
| C08 | 2: P > 0 -> false | P = 0 | invalid |
| C09 | 2: P is a good number -> false | P = None | invalid |
| C10 | 1: S = retired -> true | S = retired | skipped |
| C11 | from C02, solve condition 5 again at its edge | P = 11.3, so 20 * P = 226. B = 2.26 makes B * 100 = 226 (not less, normal) and B = 2.25 makes 225 (less, underused) | normal, then underused |
| C12 | from C03, solve condition 6 again at its edge | P = 11.3, so 80 * P = 904. B = 9.04 makes B * 100 = 904 (not more, normal) and B = 9.05 makes 905 (more, overused) | normal, then overused |
| C13 | 2: P is a good number -> false, third part | P = infinity (not finite) | invalid |

C11 and C12 are the decimal boundaries Abbas found. With ordinary floats 2.26 * 100 is not exactly equal to 20 * 11.3, so
the code now turns the hours into `Decimal(str(x))` before comparing.

After C01 to C13 every condition on the seed path has been negated at least once, and every outcome (skipped, invalid,
underused, normal, overused) has a test.
