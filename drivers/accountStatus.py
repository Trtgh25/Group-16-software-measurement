def getAccountStatus(lateReturns, damageIncidents, abusiveReported, owesMoney):
    """MD8: Work out the account status from its history."""
    counts = (lateReturns, damageIncidents)
    answers = (abusiveReported, owesMoney)

    if not all(isinstance(count, int) and not isinstance(count, bool)
               for count in counts):
        return {"status": "invalid",
                "reason": "Late returns and damage incidents must be whole numbers."}

    if lateReturns < 0 or damageIncidents < 0:
        return {"status": "invalid", "reason": "Counts cannot be negative."}

    if not all(isinstance(answer, bool) for answer in answers):
        return {"status": "invalid",
                "reason": "Abusive and owes money answers must be yes or no."}

    if abusiveReported:
        return {"status": "banned",
                "reason": "Abusive behaviour was reported. Contact customer services."}

    if owesMoney:
        return {"status": "suspended",
                "reason": "Money is owed. Suspended until it is paid."}

    if lateReturns >= 3 or damageIncidents >= 3:
        return {"status": "suspended",
                "reason": "3 or more late returns or damage incidents in 12 months."}

    if lateReturns == 2 and damageIncidents == 2:
        return {"status": "suspended",
                "reason": "2 late returns and 2 damage incidents in 12 months."}

    if lateReturns == 2 or damageIncidents == 2:
        return {"status": "warning",
                "reason": "2 late returns or damage incidents in 12 months."}

    return {"status": "active", "reason": "Account in good standing."}
