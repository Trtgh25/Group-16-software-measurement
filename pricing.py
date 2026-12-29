from datetime import date, datetime, timedelta, timezone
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
promoCodes = {
    "SAVE10": {
        "discountType": "percent",
        "discountValue": Decimal("10"),
        "minCharge": Decimal("20.00"),
        "startDate": date(2026, 12, 1),
        "expiryDate": date(2027, 1, 31),
        "active": True
    },
    "SAVE5": {
        "discountType": "fixed",
        "discountValue": Decimal("5.00"),
        "minCharge": Decimal("20.00"),
        "startDate": date(2026, 12, 1),
        "expiryDate": date(2027, 1, 31),
        "active": True
    }
}


def calcPromoDiscount(promoCode, timeCharge, bookingDate):
    if not isinstance(promoCode, str):
        raise ValueError("Promo code must be text.")

    promoCode = promoCode.strip().upper()

    if not promoCode:
        raise ValueError("Promo code cannot be blank.")

    if promoCode not in promoCodes:
        raise ValueError("Unknown promo code.")

    if isinstance(timeCharge, bool) or not isinstance(timeCharge, (int, float, Decimal)):
        raise ValueError("Time charge must be a number.")

    timeCharge = Decimal(str(timeCharge))

    if not timeCharge.is_finite():
        raise ValueError("Time charge must be finite.")

    if timeCharge < 0:
        raise ValueError("Time charge cannot be negative.")

    if not isinstance(bookingDate, date) or isinstance(bookingDate, datetime):
        raise ValueError("Booking date must be a date without a time.")

    timeCharge = timeCharge.quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

    promo = promoCodes[promoCode]

    if not promo["active"]:
        raise ValueError("Promo code is inactive.")

    if bookingDate < promo["startDate"]:
        raise ValueError("Promo code has not started.")

    if bookingDate > promo["expiryDate"]:
        raise ValueError("Promo code has expired.")

    if timeCharge < promo["minCharge"]:
        raise ValueError(
            f"Minimum time charge for this promo code is £{promo['minCharge']:.2f}."
        )

    if promo["discountType"] == "percent":
        discountAmt = timeCharge * promo["discountValue"] / Decimal("100")
    else:
        discountAmt = promo["discountValue"]

    discountAmt = discountAmt.quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

    finalTimeCharge = timeCharge - discountAmt

    return {
        "promoCode": promoCode,
        "bookingDate": bookingDate,
        "timeCharge": timeCharge,
        "discountType": promo["discountType"],
        "discountValue": promo["discountValue"],
        "discountAmt": discountAmt,
        "finalTimeCharge": finalTimeCharge
    }
def calcCancelFee(timeCharge, startTime, cancelTime, noShow=False):
    if isinstance(timeCharge, bool) or not isinstance(timeCharge, (int, float, Decimal)):
        raise ValueError("Time charge must be a number.")

    timeCharge = Decimal(str(timeCharge))

    if not timeCharge.is_finite():
        raise ValueError("Time charge must be finite.")

    if timeCharge < 0:
        raise ValueError("Time charge cannot be negative.")

    if not isinstance(startTime, datetime):
        raise ValueError("Start time must be a datetime.")

    if not isinstance(cancelTime, datetime):
        raise ValueError("Cancellation time must be a datetime.")

    if not isinstance(noShow, bool):
        raise ValueError("No-show flag must be a boolean.")

    try:
        notice = startTime - cancelTime

        if startTime.utcoffset() is not None:
            notice = (
                startTime.astimezone(timezone.utc)
                - cancelTime.astimezone(timezone.utc)
            )
    except TypeError:
        raise ValueError(
            "Start and cancellation times must use compatible time zones."
        ) from None

    if noShow and notice > timedelta(0):
        raise ValueError("A no-show cannot be recorded before the start time.")

    timeCharge = timeCharge.quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

    if noShow:
        feePct = 100
    elif notice >= timedelta(hours=24):
        feePct = 0
    elif notice >= timedelta(hours=2):
        feePct = 25
    elif notice > timedelta(0):
        feePct = 50
    else:
        feePct = 100

    feeAmt = timeCharge * feePct / Decimal("100")
    feeAmt = feeAmt.quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

    return {
        "timeCharge": timeCharge,
        "noticeHrs": notice / timedelta(hours=1),
        "noShow": noShow,
        "feePct": feePct,
        "feeAmt": feeAmt
    }
def calcLateFee(carCategory, dueTime, returnTime):
    tariffs = {
        "economy": 600,
        "standard": 900,
        "premium": 1500
    }

    graceMins = 15

    if not isinstance(carCategory, str):
        raise ValueError("Vehicle category must be text.")

    carCategory = carCategory.strip().lower()

    if carCategory not in tariffs:
        raise ValueError("Unknown vehicle category.")

    if not isinstance(dueTime, datetime):
        raise ValueError("Due time must be a datetime.")

    if not isinstance(returnTime, datetime):
        raise ValueError("Return time must be a datetime.")

    try:
        late = returnTime - dueTime

        if dueTime.utcoffset() is not None:
            late = (
                returnTime.astimezone(timezone.utc)
                - dueTime.astimezone(timezone.utc)
            )
    except TypeError:
        raise ValueError(
            "Due and return times must use compatible time zones."
        ) from None

    if late < timedelta(0):
        late = timedelta(0)

    chargeableTime = late - timedelta(minutes=graceMins)

    if chargeableTime <= timedelta(0):
        chargedHrs = 0
    else:
        chargedHrs, remainder = divmod(
            chargeableTime, timedelta(hours=1)
        )

        if remainder:
            chargedHrs += 1

    hourlyPence = tariffs[carCategory]

    hourlyRate = (Decimal(hourlyPence) / Decimal("100")).quantize(
        Decimal("0.01")
    )

    feeAmt = (Decimal(chargedHrs * hourlyPence) / Decimal("100")).quantize(
        Decimal("0.01")
    )

    return {
        "carCategory": carCategory,
        "lateMins": late / timedelta(minutes=1),
        "graceMins": graceMins,
        "chargedHrs": chargedHrs,
        "hourlyRate": hourlyRate,
        "feeAmt": feeAmt
    }