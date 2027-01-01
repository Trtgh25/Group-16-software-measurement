# VF7 Search and filter the fleet - concolic derivation

Function: `search_fleet(fleet, vehicle_type=None, min_seats=None, fuel=None, only_available=False, sort_by=None)`

Concolic testing starts from one concrete seed input, records the path it takes (the list of conditions that were true or false),
then negates one condition at a time and solves for a new input that takes the other side. Each new input becomes a test in
`kb513/test/whitebox/concolic/testSearchFleetConcolic.py`.

Symbols: F fleet, T type filter, S minimum seats, U fuel filter, A only-available flag, O sort, v one vehicle.

## Seed (C01)

Seed input: F = [one car: 5 seats, petrol, available], T = "car", S = 4, U = "petrol", A = True, O = "seats".

Path condition recorded for the seed, in the order the code checks them:

1. F is a list (true)
2. S is not None and (S is not an int or S < 1) (false, because S = 4)
3. O is not None and O is not seats, price or mileage (false, because O = "seats")
4. for each v in F: T is not None and v.type != T (false)
5. S is not None and v.seats < S (false, 5 >= 4)
6. U is not None and v.fuel != U (false)
7. A and v.status != available (false)
8. O is not None, so the matches are sorted (true)
9. matches is empty (false)

Outcome: found, 1 vehicle.

## Negating one condition at a time

| ID | Condition negated | Solve for a new input | Outcome |
| --- | --- | --- | --- |
| C01 | none (the seed) | F = [car 5 seats petrol available], T = car, S = 4, U = petrol, A = True, O = seats | found |
| C02 | 7: A and v.status != available -> true | keep the seed but the car is booked | none |
| C03 | 6: v.fuel != U -> true | keep the seed but the car is diesel | none |
| C04 | 5: v.seats < S -> true | keep the seed but the car has 3 seats (3 < 4) | none |
| C05 | 4: v.type != T -> true | keep the seed but the car is a van | none |
| C06 | 8: O is not None -> false | keep the seed but O = None | found |
| C07 | 3: O not in the sorts -> true | keep the seed but O = "colour" | invalid |
| C08 | 2: S < 1 -> true | keep the seed but S = 0 | invalid |
| C09 | 2: S is not an int -> true | keep the seed but S = "4" | invalid |
| C10 | 2: S is not None -> false | keep the seed but S = None (no minimum) | found |
| C11 | 1: F is a list -> false | keep the seed but F = "fleet" | invalid |
| C12 | 4, 6: the type and fuel filters given -> false | T, S, U, A and O all left out, with a booked diesel van in F | found |
| C13 | 7: A -> false | keep the seed but A = False and the car is booked | found |
| C14 | 9: matches is empty -> true | keep the seed but F = [] | none |
| C15 | the filters are passed in -> false | call `search_fleet(F)` only, so every default value is used | found |

After C01 to C15 every condition on the seed path has been negated at least once and every outcome (found, none, invalid) has a test.
