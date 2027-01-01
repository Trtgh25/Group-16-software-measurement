from datetime import datetime, timedelta

CLEANING_GAP = timedelta(hours=1)


def is_available(status, start, end, bookings, maintenance_slots):
    """VF2: Is the vehicle free for the requested dates?"""
    if type(start) is not datetime or type(end) is not datetime:
        return {"result": "invalid",
                "reason": "Start and end must be real dates and times."}

    if end <= start:
        return {"result": "invalid", "reason": "End time must be after start time."}

    hours = (end - start).total_seconds() / 3600

    if hours < 1 or hours > 72:
        return {"result": "invalid",
                "reason": "Booking must be between 1 and 72 hours."}

    if str(status).strip().lower() != "available":
        return {"result": "unavailable", "reason": "Vehicle status must be available."}

    for bookingStart, bookingEnd in bookings:
        if start < bookingEnd + CLEANING_GAP and end + CLEANING_GAP > bookingStart:
            return {"result": "unavailable",
                    "reason": "Clashes with another booking (1 hour cleaning gap)."}

    for slotStart, slotEnd in maintenance_slots:
        if start < slotEnd and end > slotStart:
            return {"result": "unavailable",
                    "reason": "Clashes with scheduled maintenance."}

    return {"result": "available", "reason": "Vehicle is free for these dates."}
