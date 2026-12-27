INTERVALS = {"car": 10000, "van": 7500, "minibus": 7500}
ELECTRIC_BOOST = 1.5
JUMP_LIMIT = 1000
SOON_MILES = 500


def _is_good_number(value):
    return type(value) in (int, float) and value >= 0


def update_mileage(vehicle_type, fuel, status, current_reading, new_reading,
                   miles_at_last_service):
    """VF6: Is this new odometer reading allowed, and does it need a flag?"""
    vehicleType = str(vehicle_type).strip().lower()

    if vehicleType not in INTERVALS:
        return {"result": "invalid", "reason": "Vehicle type must be car, van or minibus."}

    if (not _is_good_number(current_reading) or not _is_good_number(new_reading)
            or not _is_good_number(miles_at_last_service)):
        return {"result": "invalid",
                "reason": "Readings must be numbers that are not negative."}

    if miles_at_last_service > current_reading:
        return {"result": "invalid",
                "reason": "Last service reading cannot be above the current reading."}

    if str(status).strip().lower() == "retired":
        return {"result": "rejected", "reason": "A retired vehicle cannot be updated."}

    if new_reading < current_reading:
        return {"result": "rejected",
                "reason": "New reading cannot be lower than the current one."}

    interval = INTERVALS[vehicleType]

    if str(fuel).strip().lower() == "electric":
        interval = interval * ELECTRIC_BOOST

    milesLeft = interval - (new_reading - miles_at_last_service)
    suspicious = new_reading - current_reading > JUMP_LIMIT

    if milesLeft < 0:
        flag = "service needed"
    elif milesLeft <= SOON_MILES:
        flag = "service soon"
    else:
        flag = "none"

    return {"result": "updated", "reason": "Reading saved.", "new_reading": new_reading,
            "suspicious": suspicious, "service_flag": flag}
