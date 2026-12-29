from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP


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
def calcMileageCharge(carCategory, startMileage, endMileage):
    tariffs = {
        "economy": 20,
        "standard": 25,
        "premium": 35
    }

    includedMiles = Decimal("20")

    if not isinstance(carCategory, str):
        raise ValueError("Vehicle category must be text.")

    carCategory = carCategory.strip().lower()

    if carCategory not in tariffs:
        raise ValueError("Unknown vehicle category.")

    if isinstance(startMileage, bool) or not isinstance(startMileage, (int, float, Decimal)):
        raise ValueError("Start mileage must be a number.")

    if isinstance(endMileage, bool) or not isinstance(endMileage, (int, float, Decimal)):
        raise ValueError("End mileage must be a number.")

    startMileage = Decimal(str(startMileage))
    endMileage = Decimal(str(endMileage))

    if not startMileage.is_finite():
        raise ValueError("Start mileage must be finite.")

    if not endMileage.is_finite():
        raise ValueError("End mileage must be finite.")

    if startMileage < 0:
        raise ValueError("Start mileage cannot be negative.")

    if endMileage < 0:
        raise ValueError("End mileage cannot be negative.")

    if endMileage < startMileage:
        raise ValueError("End mileage cannot be below start mileage.")

    milesDriven = endMileage - startMileage
    chargedMiles = milesDriven - includedMiles

    if chargedMiles < 0:
        chargedMiles = Decimal("0")

    mileageCharge = chargedMiles * tariffs[carCategory] / Decimal("100")
    mileageCharge = mileageCharge.quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

    return {
        "carCategory": carCategory,
        "milesDriven": milesDriven,
        "includedMiles": includedMiles,
        "chargedMiles": chargedMiles,
        "mileageCharge": mileageCharge
    }

def calcMembershipDiscount(membershipLevel, timeCharge, membershipStatus="active"):
    discounts = {
        "basic": 0,
        "silver": 5,
        "gold": 10
    }

    if not isinstance(membershipLevel, str):
        raise ValueError("Membership level must be text.")

    membershipLevel = membershipLevel.strip().lower()

    if membershipLevel not in discounts:
        raise ValueError("Unknown membership level.")

    if isinstance(timeCharge, bool) or not isinstance(timeCharge, (int, float, Decimal)):
        raise ValueError("Time charge must be a number.")

    timeCharge = Decimal(str(timeCharge))

    if not timeCharge.is_finite():
        raise ValueError("Time charge must be finite.")

    if timeCharge < 0:
        raise ValueError("Time charge cannot be negative.")

    timeCharge = timeCharge.quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

    if not isinstance(membershipStatus, str):
        raise ValueError("Membership status must be text.")

    membershipStatus = membershipStatus.strip().lower()

    if membershipStatus not in ("active", "suspended"):
        raise ValueError("Unknown membership status.")

    discountPct = discounts[membershipLevel]

    if membershipStatus == "suspended":
        discountPct = 0

    discountAmt = timeCharge * discountPct / Decimal("100")
    discountAmt = discountAmt.quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

    finalTimeCharge = timeCharge - discountAmt

    return {
        "membershipLevel": membershipLevel,
        "timeCharge": timeCharge,
        "discountPct": discountPct,
        "discountAmt": discountAmt,
        "finalTimeCharge": finalTimeCharge
    }