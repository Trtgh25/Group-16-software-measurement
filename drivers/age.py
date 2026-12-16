def checkAgeEligibility(age):
    """MD1: Is the driver old enough, and for which car categories?"""
    if age is None:
        return {"result": "invalid", "reason": "Age is missing."}

    if isinstance(age, bool) or not isinstance(age, (int, float)):
        return {"result": "invalid", "reason": "Age must be a number."}

    if isinstance(age, float) and not age.is_integer():
        return {"result": "invalid", "reason": "Age must be a whole number."}

    if age < 0:
        return {"result": "invalid", "reason": "Age cannot be negative."}

    if age > 100:
        return {"result": "invalid", "reason": "Age is not realistic."}

    age = int(age)

    if age < 21:
        return {"result": "rejected", "reason": "Drivers must be at least 21."}

    if age <= 24:
        return {"result": "normalCarsOnly",
                "reason": "Drivers aged 21 to 24 can hire normal cars only."}

    if age <= 29:
        return {"result": "normalCarsOnly",
                "reason": "Special vehicles need drivers aged 30 or over."}

    return {"result": "allCars", "reason": "Old enough for all car categories."}
