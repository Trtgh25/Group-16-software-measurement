from datetime import date

WARNING_DAYS = 30
MOT_FREE_YEARS = 3


def check_compliance(vehicle_age_years, mot_expiry, insurance_expiry, today):
    """VF8: Is the vehicle legal to rent out (MOT and insurance)?"""
    if type(today) is not date or type(insurance_expiry) is not date:
        return {"result": "invalid", "reason": "Today and the insurance expiry must be real dates."}

    if type(vehicle_age_years) not in (int, float) or not vehicle_age_years >= 0:
        return {"result": "invalid", "reason": "Vehicle age must be 0 or more."}

    # vehicles under 3 years old do not need an MOT yet
    needsMot = vehicle_age_years >= MOT_FREE_YEARS

    if needsMot and type(mot_expiry) is not date:
        return {"result": "invalid", "reason": "MOT expiry must be a real date."}

    expired = []
    warnings = []

    if needsMot:
        if mot_expiry < today:
            expired.append("MOT has expired.")
        elif (mot_expiry - today).days <= WARNING_DAYS:
            warnings.append("MOT runs out within 30 days.")

    if insurance_expiry < today:
        expired.append("Insurance has expired.")
    elif (insurance_expiry - today).days <= WARNING_DAYS:
        warnings.append("Insurance runs out within 30 days.")

    if expired:
        return {"result": "blocked", "reason": " ".join(expired + warnings)}

    if warnings:
        return {"result": "warning", "reason": " ".join(warnings)}

    if not needsMot:
        return {"result": "ok", "reason": "Insurance is in date. MOT check skipped because the vehicle is under 3 years old."}

    return {"result": "ok", "reason": "MOT and insurance are in date."}
