from datetime import date, timedelta

LEVELS = ["OK", "due soon", "overdue", "critical"]
INTERVALS = {"car": 10000, "van": 7500, "minibus": 7500}
ELECTRIC_BOOST = 1.5


def maintenance_due(vehicle_type, fuel, miles_since_service, last_service_date, today):
    """VF5: Does this vehicle need a service?"""
    vehicleType = str(vehicle_type).strip().lower()

    if vehicleType not in INTERVALS:
        return {"result": "invalid", "reason": "Vehicle type must be car, van or minibus."}

    if type(miles_since_service) not in (int, float) or not miles_since_service >= 0:
        return {"result": "invalid", "reason": "Miles since service must be 0 or more."}

    if type(last_service_date) is not date or type(today) is not date or last_service_date > today:
        return {"result": "invalid",
                "reason": "Dates must be real dates and the service cannot be in the future."}

    interval = INTERVALS[vehicleType]

    if str(fuel).strip().lower() == "electric":
        interval = interval * ELECTRIC_BOOST

    milesOver = miles_since_service - interval

    if milesOver > 2000:
        milesLevel = 3
    elif milesOver > 0:
        milesLevel = 2
    elif milesOver >= -500:
        milesLevel = 1
    else:
        milesLevel = 0

    dueDate = last_service_date + timedelta(days=365)
    daysOver = (today - dueDate).days

    if daysOver > 0:
        timeLevel = 2
    elif daysOver >= -14:
        timeLevel = 1
    else:
        timeLevel = 0

    # if mileage and time disagree, the worse one wins
    level = max(milesLevel, timeLevel)

    return {"result": LEVELS[level],
            "reason": "Mileage says " + LEVELS[milesLevel] + ", time says " + LEVELS[timeLevel] + "."}
