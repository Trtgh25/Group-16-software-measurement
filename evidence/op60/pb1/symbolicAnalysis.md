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
