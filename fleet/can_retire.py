from decimal import Decimal

AGE_LIMIT = 12
MILEAGE_LIMIT = 150000
ELECTRIC_MILEAGE_LIMIT = 200000


def _is_good_number(value):
    return type(value) in (int, float) and value >= 0


def can_retire(age_years, mileage, fuel, repair_cost, market_value, status, has_open_bookings):
    """VF9: Is this vehicle allowed to be retired, and should it be?"""
    if (not _is_good_number(age_years) or not _is_good_number(mileage)
            or not _is_good_number(repair_cost)):
        return {"result": "invalid", "reason": "Age, mileage and repair cost must be 0 or more."}

    if not _is_good_number(market_value) or market_value <= 0:
        return {"result": "invalid", "reason": "Market value must be more than 0."}

    if type(has_open_bookings) is not bool:
        return {"result": "invalid", "reason": "Open bookings must be True or False."}

    if str(status).strip().lower() == "retired":
        return {"result": "rejected", "reason": "Vehicle is already retired."}

    if has_open_bookings:
        return {"result": "rejected", "reason": "Vehicle has current or future bookings."}

    mileageLimit = MILEAGE_LIMIT

    if str(fuel).strip().lower() == "electric":
        mileageLimit = ELECTRIC_MILEAGE_LIMIT

    rules = []

    if age_years > AGE_LIMIT:
        rules.append("Older than 12 years.")

    if mileage > mileageLimit:
        rules.append("Mileage is over " + str(mileageLimit) + " miles.")

    # repair cost more than 60% of the value. Decimal is used so that pennies are exact
    # (6000.09 on 10000.15 is exactly 60%, and normal floats get this wrong)
    if Decimal(str(repair_cost)) * 10 > Decimal(str(market_value)) * 6:
        rules.append("Repair cost is more than 60% of its value.")

    if rules:
        return {"result": "retire", "reason": " ".join(rules)}

    return {"result": "keep", "reason": "No retirement rule applies."}
