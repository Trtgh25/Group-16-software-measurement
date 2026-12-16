from datetime import date


def checkLicenceValidity(licenceType, autoOnly, carTransmission, nameOnLicence,
                         accountName, dobOnLicence, accountDob, bringsPhysical,
                         expiryDate, rentalStart, rentalEnd):
    """MD2: Is the licence valid and does it match the account?"""
    required = (licenceType, autoOnly, carTransmission, nameOnLicence,
                accountName, dobOnLicence, accountDob, bringsPhysical,
                expiryDate, rentalStart, rentalEnd)

    if None in required:
        return {"result": "invalid", "reason": "Licence details are missing."}

    dates = (dobOnLicence, accountDob, expiryDate, rentalStart, rentalEnd)

    if not all(type(value) is date for value in dates):
        return {"result": "invalid", "reason": "Dates must be real dates."}

    if not isinstance(autoOnly, bool) or not isinstance(bringsPhysical, bool):
        return {"result": "invalid",
                "reason": "Automatic only and physical licence must be yes or no."}

    names = (nameOnLicence, accountName)

    if not all(isinstance(name, str) and name.strip() for name in names):
        return {"result": "invalid", "reason": "Names must be filled in as text."}

    if rentalEnd < rentalStart:
        return {"result": "invalid",
                "reason": "Rental end must not be before rental start."}

    transmission = str(carTransmission).strip().lower()

    if transmission not in ("manual", "automatic"):
        return {"result": "invalid",
                "reason": "Car transmission must be manual or automatic."}

    kind = str(licenceType).strip().lower()

    if kind == "provisional":
        return {"result": "rejected",
                "reason": "Provisional licences are not accepted."}

    if kind != "full":
        return {"result": "invalid", "reason": "Unknown licence type."}

    if nameOnLicence.strip().lower() != accountName.strip().lower():
        return {"result": "rejected",
                "reason": "Name on licence does not match the account."}

    if dobOnLicence != accountDob:
        return {"result": "rejected",
                "reason": "Date of birth on licence does not match the account."}

    if not bringsPhysical:
        return {"result": "rejected",
                "reason": "A physical licence must be shown at collection."}

    if expiryDate < rentalEnd:
        return {"result": "rejected",
                "reason": "Licence expires before the rental ends."}

    if autoOnly:
        if transmission == "manual":
            return {"result": "rejected",
                    "reason": "Automatic-only licence cannot drive a manual car."}

        return {"result": "automaticCarsOnly",
                "reason": "Licence is valid for automatic cars only."}

    return {"result": "approved", "reason": "Licence is valid."}
