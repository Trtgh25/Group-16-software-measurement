# VF1 Register a vehicle - symbolic execution tree

Symbolic inputs: P plate, V VIN, E existing plates, C current year, Y year, S seats, T vehicle type, F fuel.
compact(x) means the plate with all spaces removed and in capitals. tidy(x) means the text with spaces removed from the ends (and lower case for T and F).

```
register_vehicle(P, V, Y, S, T, F, E, C)
|
+-- P not text, or P blank ............................... P1  invalid (plate required)
+-- P non-blank text
    +-- V not text, or V blank ........................... P2  invalid (VIN required)
    +-- V non-blank text
        +-- E not a list/tuple/set, or an item is not text ... P3  invalid (existing plates)
        +-- E is fine
            +-- C is a bool, or not an int ............... P4  invalid (current year)
            +-- C is an int
                +-- compact(P) in compact(E) ............. P5  rejected (duplicate plate)
                +-- compact(P) not in compact(E)
                    +-- len(tidy(V)) != 17 ............... P6  rejected (VIN length)
                    +-- V is 17 characters
                        +-- Y is a bool, or not an int ... P7  invalid (year type)
                        +-- Y is an int
                            +-- Y < 1990 or Y > C ........ P8  rejected (year range)
                            +-- 1990 <= Y <= C
                                +-- S is a bool, or not an int .. P9  invalid (seats type)
                                +-- S is an int
                                    +-- S < 1 or S > 9 ... P10 rejected (seats range)
                                    +-- 1 <= S <= 9
                                        +-- tidy(T) not in {car, van, minibus} ... P11 rejected (type)
                                        +-- tidy(T) valid
                                            +-- tidy(F) not valid ... P12 rejected (fuel)
                                            +-- tidy(F) valid ....... P13 registered
```

| Path | Path condition (in addition to the conditions above it) | Chosen input | Expected |
| --- | --- | --- | --- |
| P1 | P not text OR P blank | P = None; P = "  " | invalid |
| P2 | V not text OR V blank | V = None; V = "  " | invalid |
| P3 | E not a list, tuple or set OR an item of E is not text | E = None; E = ["AB12 XYZ", 7] | invalid |
| P4 | C is a bool OR C is not an int | C = True; C = "2026" | invalid |
| P5 | compact(P) in compact(E) | P = "ab12cde", E = ["AB12 CDE"] | rejected |
| P6 | len(tidy(V)) != 17 | V = "ABC" | rejected |
| P7 | Y is a bool OR Y is not an int | Y = False; Y = 1999.5 | invalid |
| P8 | Y < 1990 OR Y > C | Y = 1980; Y = 2027 | rejected |
| P9 | S is a bool OR S is not an int | S = True; S = "four" | invalid |
| P10 | S < 1 OR S > 9 | S = -3; S = 12 | rejected |
| P11 | tidy(T) not in {car, van, minibus} | T = "tractor" | rejected |
| P12 | tidy(F) not in {petrol, diesel, electric, hybrid} | F = "coal" | rejected |
| P13 | all the conditions above are false | P = "AB12 CDE", Y = 2020, S = 5, T = car, F = petrol | registered |

C is fixed at 2026 in most tests. Cyclomatic complexity: 12 ifs + 8 extra conditions (and/or) + 1 = 21.
