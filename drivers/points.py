SERIOUS_PREFIXES = ("DR", "DD")
SERIOUS_CODES = ("IN10",)


def checkPointsAndEndorsements(age, points, endorsements, hasDvlaCode):
    """MD4: Do penalty points or endorsements restrict the driver?"""
    if isinstance(age, bool) or not isinstance(age, int) or not 0 <= age <= 100:
        return {"result": "invalid",
                "reason": "Age must be a whole number from 0 to 100."}

    if not isinstance(hasDvlaCode, bool):
        return {"result": "invalid",
                "reason": "DVLA check code answer must be yes or no."}

    if not isinstance(endorsements, (list, tuple)):
        return {"result": "invalid",
                "reason": "Endorsements must be a list of codes."}

    if not all(isinstance(code, str) and code.strip() for code in endorsements):
        return {"result": "invalid",
                "reason": "Each endorsement must be a code such as SP30."}

    if not hasDvlaCode:
        return {"result": "rejected",
                "reason": "A DVLA check code or printed record is needed."}

    if isinstance(points, bool) or not isinstance(points, int) or points < 0:
        return {"result": "rejected",
                "reason": "Penalty points must be a whole number of 0 or more."}

    codes = [code.strip().upper() for code in endorsements]

    if any(code.startswith(SERIOUS_PREFIXES) or code in SERIOUS_CODES
           for code in codes):
        return {"result": "rejected",
                "reason": "Serious endorsement (DR, DD or IN10) on the licence."}

    if points >= 9:
        return {"result": "rejected", "reason": "9 or more penalty points."}

    if age < 25 and points >= 7:
        return {"result": "rejected",
                "reason": "Drivers aged under 25 cannot have 7 or more points."}

    if points <= 3:
        return {"result": "allCars",
                "reason": "Points and endorsements allow all cars."}

    return {"result": "normalCarsOnly",
            "reason": "4 to 8 points allow normal cars only."}
