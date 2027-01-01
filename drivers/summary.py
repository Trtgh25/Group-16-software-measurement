KNOWN_RESULTS = {
    "Age": ("allCars", "normalCarsOnly", "rejected", "invalid"),
    "Licence": ("approved", "automaticCarsOnly", "rejected", "invalid"),
    "Years held": ("allCars", "normalCarsOnly", "pending", "rejected", "invalid"),
    "Points": ("allCars", "normalCarsOnly", "rejected", "invalid"),
    "Documents": ("approved", "rejected", "invalid"),
}
RESTRICTED = ("normalCarsOnly", "automaticCarsOnly")


def summariseEligibility(ageResult, licenceResult, yearsResult,
                         pointsResult, documentsResult, carCategory):
    """MD6: Combine MD1-MD5 into one result with every reason."""
    checks = (("Age", ageResult), ("Licence", licenceResult),
              ("Years held", yearsResult), ("Points", pointsResult),
              ("Documents", documentsResult))

    if not isinstance(carCategory, str) or \
            carCategory.strip().lower() not in ("normal", "special"):
        return {"result": "invalid", "canBook": False,
                "reasons": ["Car category must be normal or special."]}

    for name, check in checks:
        if not isinstance(check, dict) or \
                check.get("result") not in KNOWN_RESULTS[name]:
            return {"result": "invalid", "canBook": False,
                    "reasons": [name + " check gave an unknown result."]}

    lines = [(check["result"], name + ": " + str(check.get("reason", "")))
             for name, check in checks]

    badInput = [line for result, line in lines if result == "invalid"]

    if badInput:
        return {"result": "invalid", "canBook": False, "reasons": badInput}

    failed = [line for result, line in lines if result == "rejected"]

    if failed:
        return {"result": "rejected", "canBook": False, "reasons": failed}

    waiting = [line for result, line in lines if result == "pending"]

    if waiting:
        return {"result": "pending", "canBook": False, "reasons": waiting}

    limits = [line for result, line in lines if result in RESTRICTED]

    if not limits:
        return {"result": "allCars", "canBook": True,
                "reasons": ["Every check passed for all cars."]}

    if carCategory.strip().lower() == "special":
        return {"result": "normalCarsOnly", "canBook": False,
                "reasons": limits + ["The chosen special vehicle cannot be booked."]}

    return {"result": "normalCarsOnly", "canBook": True, "reasons": limits}
