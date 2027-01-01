import json
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from uuid import uuid4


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
def createInvoice(bookingId, memberId, carCategory, startTime, endTime,
                  bookingDate, membershipLevel="basic", promoCode=None,
                  bookingStatus="completed", startMileage=None,
                  endMileage=None, returnTime=None, cancelTime=None,
                  invoiceDir="invoices"):
    if not isinstance(bookingId, str) or not bookingId.strip():
        raise ValueError("Booking ID must be non-empty text.")

    bookingId = bookingId.strip()

    if "\n" in bookingId or "\r" in bookingId:
        raise ValueError("Booking ID must be on one line.")

    if not isinstance(memberId, str) or not memberId.strip():
        raise ValueError("Member ID must be non-empty text.")

    memberId = memberId.strip()

    if "\n" in memberId or "\r" in memberId:
        raise ValueError("Member ID must be on one line.")

    if not isinstance(bookingStatus, str):
        raise ValueError("Booking status must be text.")

    bookingStatus = bookingStatus.strip().lower()

    if bookingStatus not in ("completed", "cancelled", "noshow"):
        raise ValueError("Unknown booking status.")

    if not isinstance(bookingDate, date) or isinstance(bookingDate, datetime):
        raise ValueError("Booking date must be a date without a time.")

    if not isinstance(invoiceDir, (str, Path)):
        raise ValueError("Invoice directory must be text or a Path.")

    if isinstance(invoiceDir, str) and not invoiceDir.strip():
        raise ValueError("Invoice directory cannot be blank.")

    timeResult = calcTimeCharge(carCategory, startTime, endTime)
    membershipResult = calcMembershipDiscount(
        membershipLevel, timeResult["timeCharge"]
    )

    membershipDiscount = membershipResult["discountAmt"]
    promoDiscount = Decimal("0.00")
    promoName = "Not used"
    finalTimeCharge = membershipResult["finalTimeCharge"]

    if promoCode is not None:
        promoResult = calcPromoDiscount(
            promoCode, finalTimeCharge, bookingDate
        )
        promoCode = promoResult["promoCode"]
        promoName = promoCode
        promoDiscount = promoResult["discountAmt"]
        finalTimeCharge = promoResult["finalTimeCharge"]

    billedTimeCharge = Decimal("0.00")
    mileageCharge = Decimal("0.00")
    lateFee = Decimal("0.00")
    cancelFee = Decimal("0.00")

    if bookingStatus == "completed":
        if cancelTime is not None:
            raise ValueError("Completed bookings cannot have a cancellation time.")

        mileageResult = calcMileageCharge(
            timeResult["carCategory"], startMileage, endMileage
        )
        lateResult = calcLateFee(
            timeResult["carCategory"], endTime, returnTime
        )

        actualDuration = returnTime - startTime

        if startTime.utcoffset() is not None:
            actualDuration = (
                returnTime.astimezone(timezone.utc)
                - startTime.astimezone(timezone.utc)
            )

        if actualDuration < timedelta(0):
            raise ValueError("Return time cannot be before booking start.")

        billedTimeCharge = finalTimeCharge
        mileageCharge = mileageResult["mileageCharge"]
        lateFee = lateResult["feeAmt"]
        eventTime = returnTime
    else:
        if returnTime is not None:
            raise ValueError(
                "Cancelled and no-show bookings cannot have a return time."
            )

        cancelResult = calcCancelFee(
            finalTimeCharge, startTime, cancelTime,
            noShow=bookingStatus == "noshow"
        )
        cancelFee = cancelResult["feeAmt"]
        eventTime = cancelTime

    total = billedTimeCharge + mileageCharge + lateFee + cancelFee
    total = total.quantize(Decimal("0.01"))

    invoiceId = "INV-" + uuid4().hex.upper()
    issuedDate = date.today().isoformat()

    statusNames = {
        "completed": "Completed",
        "cancelled": "Cancelled",
        "noshow": "No-show"
    }

    eventNames = {
        "completed": "Return time",
        "cancelled": "Cancellation time",
        "noshow": "No-show recorded"
    }

    invoiceText = "\n".join([
        "CAR SHARING INVOICE",
        f"Invoice ID: {invoiceId}",
        f"Booking ID: {bookingId}",
        f"Member ID: {memberId}",
        f"Issue date: {issuedDate}",
        f"Status: {statusNames[bookingStatus]}",
        f"Vehicle category: {timeResult['carCategory']}",
        f"Membership: {membershipResult['membershipLevel']}",
        f"Promo code: {promoName}",
        f"Booking date: {bookingDate.isoformat()}",
        f"Booked start: {startTime.isoformat()}",
        f"Booked end: {endTime.isoformat()}",
        f"{eventNames[bookingStatus]}: {eventTime.isoformat()}",
        "",
        "BOOKING PRICE CALCULATION",
        f"Original time charge: GBP {timeResult['timeCharge']:.2f}",
        f"Membership discount: -GBP {membershipDiscount:.2f}",
        f"Promo discount: -GBP {promoDiscount:.2f}",
        f"Discounted time charge: GBP {finalTimeCharge:.2f}",
        "",
        "INVOICE CHARGES",
        f"Billed time charge: GBP {billedTimeCharge:.2f}",
        f"Mileage charge: GBP {mileageCharge:.2f}",
        f"Late-return fee: GBP {lateFee:.2f}",
        f"Cancellation/no-show fee: GBP {cancelFee:.2f}",
        "",
        f"Total due: GBP {total:.2f}",
        ""
    ])

    invoiceDir = Path(invoiceDir).resolve()
    invoiceDir.mkdir(parents=True, exist_ok=True)
    invoicePath = invoiceDir / (invoiceId + ".txt")

    with invoicePath.open("x", encoding="utf-8") as invoiceFile:
        invoiceFile.write(invoiceText)

    return {
        "invoiceId": invoiceId,
        "bookingId": bookingId,
        "memberId": memberId,
        "issuedDate": issuedDate,
        "bookingStatus": bookingStatus,
        "carCategory": timeResult["carCategory"],
        "membershipLevel": membershipResult["membershipLevel"],
        "promoCode": promoCode,
        "currency": "GBP",
        "originalTimeCharge": timeResult["timeCharge"],
        "membershipDiscount": membershipDiscount,
        "promoDiscount": promoDiscount,
        "finalTimeCharge": finalTimeCharge,
        "billedTimeCharge": billedTimeCharge,
        "mileageCharge": mileageCharge,
        "lateFee": lateFee,
        "cancelFee": cancelFee,
        "total": total,
        "invoiceText": invoiceText,
        "invoicePath": str(invoicePath)
    }

def recordPayment(invoiceId, amount, paymentMethod="card", success=True,
                  invoiceDir="invoices", paymentDir="payments"):
    if not isinstance(invoiceId, str) or not invoiceId.strip():
        raise ValueError("Invoice ID must be non-empty text.")

    invoiceId = invoiceId.strip().upper()

    if not invoiceId.startswith("INV-") or not invoiceId[4:].isalnum():
        raise ValueError("Invalid invoice ID.")

    if isinstance(amount, bool) or not isinstance(amount, (int, float, Decimal)):
        raise ValueError("Payment amount must be a number.")

    amount = Decimal(str(amount))

    if not amount.is_finite() or amount < 0:
        raise ValueError("Payment amount must be finite and non-negative.")

    if not isinstance(paymentMethod, str):
        raise ValueError("Payment method must be text.")

    methods = {
        "card": "card",
        "bank transfer": "bankTransfer",
        "banktransfer": "bankTransfer"
    }
    paymentMethod = paymentMethod.strip().lower()

    if paymentMethod not in methods:
        raise ValueError("Payment method must be card or bank transfer.")

    paymentMethod = methods[paymentMethod]

    if not isinstance(success, bool):
        raise ValueError("Success flag must be a boolean.")

    invoicePath = Path(invoiceDir) / (invoiceId + ".txt")
    paymentDir = Path(paymentDir).resolve()

    if not invoicePath.is_file():
        raise ValueError("Invoice does not exist.")

    fields = {}

    for line in invoicePath.read_text(encoding="utf-8").splitlines():
        if ": " in line:
            label, value = line.split(": ", 1)
            fields[label] = value.strip()

    try:
        totalText = fields["Total due"]
        invoiceTotal = Decimal(totalText[4:])
        bookingId = fields["Booking ID"]
        memberId = fields["Member ID"]

        if fields["Invoice ID"] != invoiceId or not totalText.startswith("GBP "):
            raise ValueError("Invalid invoice file.")

        if amount != invoiceTotal:
            raise ValueError("Payment amount must match the invoice total.")
    except (KeyError, InvalidOperation):
        raise ValueError("Invalid invoice file.") from None

    amount = invoiceTotal
    settledPath = paymentDir / ("SETTLED-" + invoiceId + ".txt")

    if settledPath.exists():
        raise ValueError("Invoice has already been settled.")

    paidAmount = Decimal("0.00")

    if amount == 0:
        status = "settled"
        paymentMethod = "notRequired"
    elif success:
        status = "paid"
        paidAmount = amount
    else:
        status = "declined"

    paymentId = "PAY-" + uuid4().hex.upper()
    payment = {
        "paymentId": paymentId,
        "invoiceId": invoiceId,
        "bookingId": bookingId,
        "memberId": memberId,
        "paymentDate": datetime.now(timezone.utc).isoformat(),
        "paymentMethod": paymentMethod,
        "currency": "GBP",
        "invoiceTotal": amount,
        "amount": amount,
        "paidAmount": paidAmount,
        "status": status
    }

    saved = payment.copy()

    for field in ("invoiceTotal", "amount", "paidAmount"):
        saved[field] = format(payment[field], ".2f")

    paymentText = json.dumps(saved, indent=4) + "\n"
    paymentDir.mkdir(parents=True, exist_ok=True)

    if status == "declined":
        paymentPath = paymentDir / (paymentId + ".txt")
    else:
        paymentPath = settledPath

    with paymentPath.open("x", encoding="utf-8") as paymentFile:
        paymentFile.write(paymentText)

    payment["paymentPath"] = str(paymentPath)
    payment["paymentText"] = paymentText
    return payment

def recordRefund(invoiceId, amount, reason, paymentDir="payments",
                 refundDir="refunds"):
    if not isinstance(invoiceId, str) or not invoiceId.strip():
        raise ValueError("Invoice ID must be non-empty text.")

    invoiceId = invoiceId.strip().upper()

    if not invoiceId.startswith("INV-") or not invoiceId[4:].isalnum():
        raise ValueError("Invalid invoice ID.")

    if isinstance(amount, bool) or not isinstance(amount, (int, float, Decimal)):
        raise ValueError("Refund amount must be a number.")

    amount = Decimal(str(amount))

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Refund amount must be finite and greater than zero.")

    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("Refund reason must be non-empty text.")

    reason = reason.strip()
    paymentPath = Path(paymentDir) / ("SETTLED-" + invoiceId + ".txt")

    if not paymentPath.is_file():
        raise ValueError("No successful payment exists for this invoice.")

    try:
        payment = json.loads(paymentPath.read_text(encoding="utf-8"))
        paidAmount = Decimal(payment["paidAmount"])
        paymentId = payment["paymentId"]
        paymentMethod = payment["paymentMethod"]
        paymentStatus = payment["status"]
        paymentInvoiceId = payment["invoiceId"]
    except (KeyError, InvalidOperation, json.JSONDecodeError):
        raise ValueError("Invalid payment record.") from None

    if (
        paymentInvoiceId != invoiceId
        or paymentStatus != "paid"
        or not paidAmount.is_finite()
        or paidAmount <= 0
    ):
        raise ValueError("Only a matching successful payment can be refunded.")

    invoiceRefundDir = Path(refundDir).resolve() / invoiceId
    totalRefunded = Decimal("0.00")

    for refundFile in invoiceRefundDir.glob("REF-*.txt"):
        savedRefund = json.loads(refundFile.read_text(encoding="utf-8"))
        totalRefunded += Decimal(savedRefund["amount"])

    remainingAmount = paidAmount - totalRefunded

    if amount > remainingAmount:
        raise ValueError("Refund amount exceeds the remaining paid balance.")

    roundedAmount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    if amount != roundedAmount:
        raise ValueError("Refund amount must use whole pence.")

    amount = roundedAmount
    totalRefunded += amount
    remainingAmount -= amount

    refundId = "REF-" + uuid4().hex.upper()
    refund = {
        "refundId": refundId,
        "invoiceId": invoiceId,
        "paymentId": paymentId,
        "paymentMethod": paymentMethod,
        "refundDate": datetime.now(timezone.utc).isoformat(),
        "reason": reason,
        "currency": "GBP",
        "paidAmount": paidAmount,
        "amount": amount,
        "totalRefunded": totalRefunded,
        "remainingAmount": remainingAmount,
        "status": "refunded"
    }

    saved = refund.copy()

    for field in ("paidAmount", "amount", "totalRefunded", "remainingAmount"):
        saved[field] = format(refund[field], ".2f")

    refundText = json.dumps(saved, indent=4) + "\n"
    invoiceRefundDir.mkdir(parents=True, exist_ok=True)
    refundPath = invoiceRefundDir / (refundId + ".txt")

    with refundPath.open("x", encoding="utf-8") as refundFile:
        refundFile.write(refundText)

    refund["refundPath"] = str(refundPath)
    refund["refundText"] = refundText
    return refund