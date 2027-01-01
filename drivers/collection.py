ACCOUNT_STATUSES = ("active", "warning", "suspended", "banned")
BLOCKED_STATUSES = ("suspended", "banned")


def collectionCheck(isMainRenter, accountStatus, hasPhysicalLicence,
                    hasIdAndProof, drinkOrDrugsSuspected, abusiveOnTheDay,
                    restrictedProfession):
    """MD9: Final on-the-day check at the counter."""
    answers = (isMainRenter, hasPhysicalLicence, hasIdAndProof,
               drinkOrDrugsSuspected, abusiveOnTheDay, restrictedProfession)

    if not all(isinstance(answer, bool) for answer in answers):
        return {"result": "invalid", "reasons": ["Every answer must be yes or no."],
                "reportAbusive": False, "specialInsurance": False}

    if not isinstance(accountStatus, str) or \
            accountStatus.strip().lower() not in ACCOUNT_STATUSES:
        return {"result": "invalid",
                "reasons": ["Account status must come from the account status check."],
                "reportAbusive": False, "specialInsurance": False}

    reasons = []

    if not isMainRenter:
        reasons.append("The person collecting is not the main renter.")

    if accountStatus.strip().lower() in BLOCKED_STATUSES:
        reasons.append("The account is " + accountStatus.strip().lower() + ".")

    if not hasPhysicalLicence:
        reasons.append("The physical driving licence was not shown.")

    if not hasIdAndProof:
        reasons.append("Photo ID or proof of address was not shown.")

    if drinkOrDrugsSuspected:
        reasons.append("Drink or drugs suspected.")

    if abusiveOnTheDay:
        reasons.append("Abusive, threatening or violent behaviour.")

    if reasons:
        return {"result": "refused", "reasons": reasons,
                "reportAbusive": abusiveOnTheDay, "specialInsurance": False}

    if restrictedProfession:
        return {"result": "cleared",
                "reasons": ["Cleared. Special insurance conditions apply."],
                "reportAbusive": False, "specialInsurance": True}

    return {"result": "cleared", "reasons": ["Cleared to collect."],
            "reportAbusive": False, "specialInsurance": False}
