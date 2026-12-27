def _is_good_number(value):
    return type(value) in (int, float) and value >= 0


def calculate_usage(status, booked_hours, period_hours, maintenance_hours, days_in_service):
    """VF10: How busy was this vehicle in the period?

    days_in_service is part of the function from the backbone, but none of the
    acceptance criteria use it, so it is not used here.
    """
    if str(status).strip().lower() == "retired":
        return {"result": "skipped", "reason": "Retired vehicles are skipped."}

    if not _is_good_number(period_hours) or period_hours <= 0:
        return {"result": "invalid", "reason": "Period hours must be above 0."}

    if not _is_good_number(booked_hours) or booked_hours > period_hours:
        return {"result": "invalid",
                "reason": "Booked hours cannot be negative or more than the period."}

    if not _is_good_number(maintenance_hours) or maintenance_hours > period_hours:
        return {"result": "invalid",
                "reason": "Maintenance hours cannot be negative or more than the period."}

    usage = booked_hours * 100 / period_hours

    # compare without dividing so the 20% and 80% limits are exact
    if booked_hours * 100 < 20 * period_hours:
        level = "underused"
    elif booked_hours * 100 > 80 * period_hours:
        level = "overused"
    else:
        level = "normal"

    maintenanceFlag = maintenance_hours * 100 > 30 * period_hours

    return {"result": level, "reason": "Booked " + str(round(usage, 1)) + "% of the period.",
            "usage_percent": round(usage, 1), "maintenance_flag": maintenanceFlag}
