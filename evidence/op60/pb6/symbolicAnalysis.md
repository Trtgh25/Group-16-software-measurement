This analysis was taken manually from calcLateFee

C   Vehicle category supplied to the function.

K   C after trimming surrounding spaces and converting to lowercase.

D   Due time.

R   Actual return time.

L   Elapsed lateness before clamping. For naive times, L = R − D. For aware times, both times are converted to UTC before calculating L.

T   L after clamping negative lateness to zero.

G   Grace period of 15 minutes.

B   Chargeable duration, calculated as T − G.

Q   Whole hours in B when B is positive.

M   Remaining duration after removing Q whole hours from B.

H   Charged hours. H = 0 when B <= 0. Otherwise H = Q when M = 0, or Q + 1 when M > 0.

P   Hourly rate in pence: economy 600, standard 900, premium 1500.

F   Fee amount, calculated as H × P / 100 and represented as a Decimal with two decimal places.

V   Valid input prefix: C is text, K is a recognised category, and D/R are datetimes.

Z   Compatible time-zone awareness: both times are naive, or both are aware.

Start
|
Is C text?
|-- No  -> ValueError: category type                     S01
|-- Yes -> Normalise C to K
    |
    Is K a recognised category?
    |-- No  -> ValueError: unknown category              S02
    |-- Yes
        |
        Is D a datetime?
        |-- No  -> ValueError: due time type             S03
        |-- Yes
            |
            Is R a datetime?
            |-- No  -> ValueError: return time type      S04
            |-- Yes
                |
                Calculate initial lateness R - D
                |-- TypeError -> ValueError: time zones S05
                |-- Success
                    |
                    Is D time-zone aware?
                    |
                    |-- No -> L = R - D
                    |   |
                    |   Is L < 0?
                    |   |-- Yes -> T = 0
                    |   |          B = -15 minutes
                    |   |          H = 0; F = £0.00      S06
                    |   |-- No -> T = L
                    |       |
                    |       Is B = T - 15 minutes <= 0?
                    |       |-- Yes -> H = 0; F = £0.00  S07
                    |       |-- No -> Calculate Q and M
                    |           |
                    |           Is M > 0?
                    |           |-- No  -> H = Q         S08
                    |           |-- Yes -> H = Q + 1     S09
                    |           |
                    |           F = H × P / 100
                    |
                    |-- Yes -> L = UTC(R) - UTC(D)
                        |
                        Is L < 0?
                        |-- Yes -> T = 0
                        |          B = -15 minutes
                        |          H = 0; F = £0.00
                        |-- No -> T = L
                            |
                            Is B = T - 15 minutes <= 0?
                            |-- Yes -> H = 0; F = £0.00
                            |-- No -> Calculate Q and M
                                |
                                Is M > 0?
                                |-- No  -> H = Q
                                |-- Yes -> H = Q + 1     S10
                                |
                                F = H × P / 100

Every successful path returns the fee breakdown.

Path conditions

S01   Conditions: C is not text.   Input: C = None.   Outcome: ValueError for category type.

S02   Conditions: C is text AND K is not recognised.   Input: C = "luxury".   Outcome: ValueError for unknown category.

S03   Conditions: C is text AND K is recognised AND D is not a datetime.   Input: D = None.   Outcome: ValueError for due time type.

S04   Conditions: C is text AND K is recognised AND D is a datetime AND R is not a datetime.   Input: R = None.   Outcome: ValueError for return time type.

S05   Conditions: V AND NOT Z.   Input: Keep D naive and give R UTC time-zone information.   Outcome: ValueError for incompatible time zones.

S06   Conditions: V AND Z AND both times are naive AND L < 0.   Input: R = D − 1 hour.   Outcome: T = 0; H = 0; F = £0.00.

S07   Conditions: V AND Z AND both times are naive AND 0 <= L <= 15 minutes.   Input: R = D + 15 minutes.   Outcome: B = 0; H = 0; F = £0.00.

S08   Conditions: V AND Z AND both times are naive AND L > 15 minutes AND M = 0.   Input: R = D + 75 minutes.   Outcome: B = 60 minutes; Q = 1; H = 1; F = £6.00.

S09   Conditions: V AND Z AND both times are naive AND L > 15 minutes AND M > 0.   Input: R = D + 16 minutes.   Outcome: B = 1 minute; Q = 0; H = 1; F = £6.00.

S10   Conditions: V AND Z AND both times are aware AND L > 15 minutes AND M > 0.   Input: D = 23 December 2026 at 09:00 UTC+02:00; R = 23 December 2026 at 07:16 UTC.   Outcome: L = 16 minutes; B = 1 minute; H = 1; F = £6.00.

concolic derivations
C01   Starting path: Valid category and datetime inputs; compatible naive times; L >= 0; B > 0; M = 0.   Seed: C = "economy"; D = 23 December 2026 at 09:00; R = D + 75 minutes.   Outcome: B = 60 minutes; H = 1; F = £6.00.

C02   Derivation: From C01, reverse M = 0 to M > 0 while preserving valid inputs, naive times, L >= 0 and B > 0.   New input: R = D + 76 minutes.   Outcome: B = 61 minutes; Q = 1; M = 1 minute; H = 2; F = £12.00.

C03   Derivation: From C01, reverse B > 0 to B <= 0 while preserving valid inputs, naive times and L >= 0.   New input: R = D + 15 minutes.   Outcome: B = 0; H = 0; F = £0.00. The remainder decision is not reached.

C04   Derivation: From C03, reverse L >= 0 to L < 0 while preserving valid inputs and compatible naive times.   New input: R = D − 1 hour.   Outcome: L is negative and is clamped to T = 0; H = 0; F = £0.00.

C05   Derivation: From C01, reverse the due-time awareness decision while preserving datetime types, compatible awareness and elapsed lateness of 75 minutes.   New inputs: Give both D and R UTC time-zone information.   Outcome: UTC normalisation runs; B = 60 minutes; H = 1; F = £6.00.

C06   Derivation: From C05, make time subtraction fail while preserving the category and datetime type checks.   New input: Remove time-zone information from R while D remains UTC-aware.   Outcome: ValueError for incompatible time zones.

C07   Derivation: From C01, reverse the return datetime type check while preserving the valid category and due time.   New input: R = None.   Outcome: ValueError for return time type.

C08   Derivation: From C01, reverse the due datetime type check while preserving the category checks.   New input: D = None.   Outcome: ValueError for due time type.

C09   Derivation: From C01, reverse recognised-category membership while preserving the text type check.   New input: C = "luxury".   Outcome: ValueError for unknown category.

C10   Derivation: From C01, reverse the category text type check.   New input: C = None.   Outcome: ValueError for category type.