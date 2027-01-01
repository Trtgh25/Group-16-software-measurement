from datetime import datetime, timedelta
from decimal import Decimal


def calcTimeCharge(carCategory, startTime, endTime):
    tariffs = {
        "economy": (400, 3200),
        "standard": (600, 4800),
        "premium": (1000, 8000)
    }

    if not isinstance(carCategory, str):
        raise ValueError("Vehicle category must be text.")

    carCategory = carCategory.strip().lower()

    if carCategory not in tariffs:
        raise ValueError("Unknown vehicle category.")

    if not isinstance(startTime, datetime):
        raise ValueError("Start time must be a datetime.")

    if not isinstance(endTime, datetime):
        raise ValueError("End time must be a datetime.")

    try:
        duration = endTime - startTime
    except TypeError:
        raise ValueError("Start and end times must use compatible time zones.") from None

    if duration <= timedelta(0):
        raise ValueError("End time must be after start time.")

    if duration < timedelta(hours=1):
        raise ValueError("Minimum booking duration is one hour.")

    chargedHrs, remainder = divmod(duration, timedelta(hours=1))

    if remainder:
        chargedHrs += 1

    hourlyPence, dailyCapPence = tariffs[carCategory]
    fullDays, remainingHrs = divmod(chargedHrs, 24)

    partDayPence = remainingHrs * hourlyPence

    if partDayPence > dailyCapPence:
        partDayPence = dailyCapPence
    totalPence = fullDays * dailyCapPence + partDayPence

    timeCharge = (Decimal(totalPence) / Decimal(100)).quantize(
        Decimal("0.01")
    )


    return {
        "carCategory": carCategory,
        "durationHrs": duration / timedelta(hours=1),
        "chargedHrs": chargedHrs,
        "timeCharge": timeCharge
    }