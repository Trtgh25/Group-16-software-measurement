# VF1 Register a vehicle - symbolic execution tree

Symbolic inputs: P plate, E existing plates, V VIN, Y year, S seats, T vehicle type, F fuel, C current year.
tidy(x) means the text with spaces removed from the ends (and upper case for the plate, lower case for T and F).

```
register_vehicle(P, V, Y, S, T, F, E, C)
|
+-- P not text, or P blank ............................... P1  rejected (plate required)
+-- P non-blank text
    +-- tidy(P) in E ..................................... P2  rejected (duplicate plate)
    +-- tidy(P) not in E
        +-- V not text, or len(V) != 17 .................. P3  rejected (VIN length)
        +-- V is 17 characters
            +-- Y is a bool, or not an int ............... P4  invalid (year type)
            +-- Y is an int
                +-- Y < 1990 or Y > C .................... P5  rejected (year range)
                +-- 1990 <= Y <= C
                    +-- S is a bool, or not an int ....... P6  invalid (seats type)
                    +-- S is an int
                        +-- S < 1 or S > 9 ............... P7  rejected (seats range)
                        +-- 1 <= S <= 9
                            +-- tidy(T) not in {car, van, minibus} ... P8  rejected (type)
                            +-- tidy(T) valid
                                +-- tidy(F) not in {petrol, diesel, electric, hybrid} ... P9  rejected (fuel)
                                +-- tidy(F) valid ........ P10 registered
```

| Path | Path condition (in addition to the conditions above it) | Chosen input | Expected |
| --- | --- | --- | --- |
| P1 | P not text OR P blank | P = None; P = "  " | rejected |
| P2 | tidy(P) in E | P = "ab12 cde", E = ["AB12 CDE"] | rejected |
| P3 | V not text OR len(V) != 17 | V = None; V = "ABC" | rejected |
| P4 | Y is a bool OR Y is not an int | Y = False; Y = 1999.5 | invalid |
| P5 | Y < 1990 OR Y > C | Y = 1980; Y = 2027 | rejected |
| P6 | S is a bool OR S is not an int | S = True; S = "four" | invalid |
| P7 | S < 1 OR S > 9 | S = -3; S = 12 | rejected |
| P8 | tidy(T) not in {car, van, minibus} | T = "tractor" | rejected |
| P9 | tidy(F) not in {petrol, diesel, electric, hybrid} | F = "coal" | rejected |
| P10 | all the conditions above are false | P = "AB12 CDE", Y = 2020, S = 5, T = car, F = petrol | registered |

C is fixed at 2026 in the tests. Cyclomatic complexity: 16 (9 if statements, 6 "or" operators, plus 1).
