from datetime import date

ID_TYPES = ("passport", "national id card")
PROOF_TYPES = ("bank statement", "utility bill", "gas bill", "electricity bill",
               "water bill", "landline bill", "council tax bill",
               "lease agreement")
MAX_PROOF_AGE_DAYS = 90


def checkDocuments(idType, idName, idExpiry, proofType, proofName,
                   proofAddress, proofDate, accountName, accountAddress,
                   rentalEnd, today):
    """MD5: Are the photo ID and proof of address acceptable?"""
    texts = (idType, idName, proofType, proofName, proofAddress,
             accountName, accountAddress)
    dates = (idExpiry, proofDate, rentalEnd, today)

    if any(value is None for value in texts + dates):
        return {"result": "invalid", "reason": "Document details are missing."}

    if not all(type(value) is date for value in dates):
        return {"result": "invalid", "reason": "Dates must be real dates."}

    if not all(isinstance(value, str) and value.strip() for value in texts):
        return {"result": "invalid",
                "reason": "Document details must be filled in as text."}

    if rentalEnd < today:
        return {"result": "invalid",
                "reason": "Rental end must not be before today."}

    (idKind, idPerson, proofKind, proofPerson, proofPlace,
     accountPerson, accountPlace) = (" ".join(value.split()).lower()
                                     for value in texts)

    if idKind not in ID_TYPES:
        return {"result": "rejected",
                "reason": "Photo ID must be a passport or national ID card."}

    if idExpiry < today:
        return {"result": "rejected", "reason": "Photo ID has expired."}

    if idExpiry < rentalEnd:
        return {"result": "rejected",
                "reason": "Photo ID expires before the rental ends."}

    if idPerson != accountPerson:
        return {"result": "rejected",
                "reason": "Name on photo ID does not match the account."}

    if proofKind not in PROOF_TYPES:
        return {"result": "rejected",
                "reason": "Proof of address type is not accepted."}

    if proofDate > today:
        return {"result": "rejected",
                "reason": "Proof of address is dated in the future."}

    if (today - proofDate).days > MAX_PROOF_AGE_DAYS:
        return {"result": "rejected",
                "reason": "Proof of address is older than 3 months."}

    if proofPlace != accountPlace:
        return {"result": "rejected",
                "reason": "Address on proof does not match the account."}

    if proofPerson != accountPerson:
        return {"result": "rejected",
                "reason": "Name on proof of address does not match the account."}

    return {"result": "approved", "reason": "Documents accepted."}
