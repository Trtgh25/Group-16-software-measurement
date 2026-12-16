from datetime import date


def checkYearsHeld(age, issueDate, carCategory, today, dvlaCode):
    """MD3: Has the driver held their licence long enough?"""
    if isinstance(age, bool) or not isinstance(age, int):
        return {"result": "invalid", "reason": "Age must be a whole number."}

    if not isinstance(today, date):
        return {"result": "invalid", "reason": "Today's date is missing."}

    category = str(carCategory).strip().lower()

    if category not in ("normal", "special"):
        return {"result": "invalid",
                "reason": "Car category must be normal or special."}

    if issueDate is None:
        if not dvlaCode:
            return {"result": "rejected",
                    "reason": "No issue date and no DVLA check code given."}

        return {"result": "pending",
                "reason": "Years held will be confirmed with the DVLA check code."}

    if not isinstance(issueDate, date):
        return {"result": "invalid", "reason": "Issue date must be a real date."}

    if issueDate > today:
        return {"result": "rejected", "reason": "Issue date is in the future."}

    yearsHeld = today.year - issueDate.year - (
        (today.month, today.day) < (issueDate.month, issueDate.day)
    )

    if yearsHeld > age - 17:
        return {"result": "rejected",
                "reason": "Issue date is before the driver turned 17."}

    required = 2 if age < 25 else 1

    if yearsHeld < required:
        return {"result": "rejected",
                "reason": "Licence has not been held long enough."}

    if yearsHeld < 2:
        if category == "special":
            return {"result": "normalCarsOnly",
                    "reason": "Special vehicles need a licence held for 2+ years."}

        return {"result": "normalCarsOnly",
                "reason": "Licence held long enough for normal cars only."}

    return {"result": "allCars", "reason": "Licence held long enough for all cars."}
