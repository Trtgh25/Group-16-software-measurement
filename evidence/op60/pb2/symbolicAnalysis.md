This analysis was taken from This analysis was derived manually from mileageTimeCharge.
C: vehicle category this is normalised by removing surrounding blank spaces and converting to lowercase.

S: starting mileage.

E: ending mileage.

D: miles driven, calculated as E - S.

M: chargeable miles.

R: rate in pence per chargeable mile.
Start
|
Is C text?
|-- No  -> ValueError
|-- Yes -> Normalise C
    |
    Is C recognised?
    |-- No  -> ValueError
    |-- Yes
        |
        Is S numeric and not a boolean?
        |-- No  -> ValueError
        |-- Yes
            |
            Is E numeric and not a boolean?
            |-- No  -> ValueError
            |-- Yes -> Convert both readings to Decimal
                |
                Is S finite?
                |-- No  -> ValueError
                |-- Yes
                    |
                    Is E finite?
                    |-- No  -> ValueError
                    |-- Yes
                        |
                        Is S negative?
                        |-- Yes -> ValueError
                        |-- No
                            |
                            Is E negative?
                            |-- Yes -> ValueError
                            |-- No
                                |
                                Is E < S?
                                |-- Yes -> ValueError
                                |-- No -> D = E - S
                                    |
                                    M = D - 20
                                    |
                                    Is M < 0?
                                    |-- Yes -> Set M to zero
                                    |          Calculate and return
                                    |-- No  -> Keep M
                                               Calculate and return