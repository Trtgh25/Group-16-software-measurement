APPROVED_MAIN_RENTER = ("allCars", "normalCarsOnly")
DRIVER_CHECKS = (
    ("Age", ("allCars", "normalCarsOnly", "rejected")),
    ("Licence", ("approved", "automaticCarsOnly", "rejected")),
    ("Years held", ("allCars", "normalCarsOnly", "pending", "rejected")),
    ("Points", ("allCars", "normalCarsOnly", "rejected")),
)
PASSED = ("allCars", "normalCarsOnly", "approved", "automaticCarsOnly")
RESTRICTED = ("normalCarsOnly", "automaticCarsOnly")
MAX_EXTRA_DRIVERS = 3


def checkAdditionalDriver(requestedByMainRenter, mainRenterStatus,
                          currentExtraDrivers, licenceNumber, dvlaCode,
                          existingLicenceNumbers, mainRenterLicence,
                          rentalStarted, driverCheckResults, carCategory):
    """MD7: Can this extra driver be added to the booking?"""
    if not isinstance(requestedByMainRenter, bool) or \
            not isinstance(rentalStarted, bool):
        return {"result": "invalid", "reasons": ["Yes/no answers must be True or False."]}

    if isinstance(currentExtraDrivers, bool) or \
            not isinstance(currentExtraDrivers, int) or currentExtraDrivers < 0:
        return {"result": "invalid",
                "reasons": ["Number of extra drivers must be a whole number of 0 or more."]}

    if not isinstance(existingLicenceNumbers, (list, tuple)) or \
            not all(isinstance(number, str) for number in existingLicenceNumbers) or \
            not isinstance(mainRenterLicence, str) or not mainRenterLicence.strip():
        return {"result": "invalid",
                "reasons": ["Licence numbers already on the booking must be text."]}

    if not isinstance(carCategory, str) or \
            carCategory.strip().lower() not in ("normal", "special"):
        return {"result": "invalid", "reasons": ["Car category must be normal or special."]}

    if not isinstance(driverCheckResults, (list, tuple)) or \
            len(driverCheckResults) != len(DRIVER_CHECKS) or \
            not all(isinstance(check, dict) and check.get("result") in known
                    for check, (name, known) in zip(driverCheckResults, DRIVER_CHECKS)):
        return {"result": "invalid",
                "reasons": ["Driver checks must be the MD1 to MD4 results in order."]}

    if not requestedByMainRenter:
        return {"result": "rejected",
                "reasons": ["Only the main renter can add extra drivers."]}

    if mainRenterStatus not in APPROVED_MAIN_RENTER:
        return {"result": "rejected",
                "reasons": ["The main renter must be approved first."]}

    if currentExtraDrivers >= MAX_EXTRA_DRIVERS:
        return {"result": "rejected",
                "reasons": ["The booking already has 3 extra drivers."]}

    if not isinstance(licenceNumber, str) or not licenceNumber.strip() or \
            not isinstance(dvlaCode, str) or not dvlaCode.strip():
        return {"result": "invalid",
                "reasons": ["Licence number and DVLA check code are needed."]}

    number = licenceNumber.strip().upper()
    taken = [other.strip().upper() for other in existingLicenceNumbers]

    if number == mainRenterLicence.strip().upper() or number in taken:
        return {"result": "rejected",
                "reasons": ["This driver is already on the booking."]}

    if rentalStarted:
        return {"result": "rejected",
                "reasons": ["Drivers cannot be added after the rental has started."]}

    failed = [name + ": " + str(check.get("reason", ""))
              for check, (name, known) in zip(driverCheckResults, DRIVER_CHECKS)
              if check["result"] not in PASSED]

    if failed:
        return {"result": "rejected", "reasons": failed}

    restricted = any(check["result"] in RESTRICTED for check in driverCheckResults)

    if restricted and carCategory.strip().lower() == "special":
        return {"result": "rejected",
                "reasons": ["This driver is approved for normal cars only."]}

    return {"result": "approved", "reasons": ["Extra driver approved."]}
