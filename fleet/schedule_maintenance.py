from datetime import date

KINDS = ("service", "repair", "inspection")


def schedule_maintenance(maintenance_date, kind, hours, today,
                         has_booking_clash, vehicles_in_maintenance_that_day):
    """VF4: Can this maintenance be booked for the vehicle?"""
    if type(maintenance_date) is not date or type(today) is not date:
        return {"result": "invalid", "reason": "Date and today must be real dates."}

    if maintenance_date < today:
        return {"result": "invalid", "reason": "Maintenance date cannot be in the past."}

    kindTidy = str(kind).strip().lower()

    if kindTidy not in KINDS:
        return {"result": "invalid",
                "reason": "Kind must be service, repair or inspection."}

    if type(hours) not in (int, float) or not (1 <= hours <= 48):
        return {"result": "invalid", "reason": "Duration must be between 1 and 48 hours."}

    if type(vehicles_in_maintenance_that_day) is not int or vehicles_in_maintenance_that_day < 0:
        return {"result": "invalid",
                "reason": "Number of vehicles in maintenance must be 0 or more."}

    # a repair needed today counts as urgent
    urgentRepair = kindTidy == "repair" and maintenance_date == today

    if has_booking_clash and not urgentRepair:
        return {"result": "rejected",
                "reason": "Clashes with a booking and it is not an urgent repair."}

    if vehicles_in_maintenance_that_day >= 2:
        return {"result": "rejected",
                "reason": "Already 2 vehicles in maintenance that day."}

    return {"result": "scheduled", "reason": "Maintenance booked.", "kind": kindTidy}
