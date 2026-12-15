from datetime import date


def checkAgeEligibility(age):
    """MD1: Is the driver old enough, and for which car categories?"""
    pass


def checkLicenceValidity(licenceType, autoOnly, carTransmission, nameOnLicence,
                         accountName, dobOnLicence, accountDob, bringsPhysical,
                         expiryDate, rentalStart, rentalEnd):
    """MD2: Is the licence valid and does it match the account?"""
    pass


def checkYearsHeld(age, issueDate, carCategory, today, dvlaCode):
    """MD3: Has the driver held their licence long enough?"""
    pass


def checkPointsAndEndorsements(age, points, endorsements, hasDvlaCode):
    """MD4: Do penalty points or endorsements restrict the driver?"""
    pass


def checkDocuments(idType, idName, idExpiry, proofType, proofName,
                   proofAddress, proofDate, accountName, accountAddress,
                   rentalEnd, today):
    """MD5: Are the photo ID and proof of address acceptable?"""
    pass


def summariseEligibility(ageResult, licenceResult, yearsResult,
                         pointsResult, documentsResult, carCategory):
    """MD6: Combine MD1-MD5 into one result with every reason."""
    pass


def checkAdditionalDriver(requestedByMainRenter, mainRenterStatus,
                          currentExtraDrivers, licenceNumber, dvlaCode,
                          existingLicenceNumbers, mainRenterLicence,
                          rentalStarted, driverCheckResults, carCategory):
    """MD7: Can this extra driver be added to the booking?"""
    pass


def getAccountStatus(lateReturns, damageIncidents, abusiveReported, owesMoney):
    """MD8: Work out the account status from its history."""
    pass


def collectionCheck(isMainRenter, accountStatus, hasPhysicalLicence,
                    hasIdAndProof, drinkOrDrugsSuspected, abusiveOnTheDay,
                    restrictedProfession):
    """MD9: Final on-the-day check at the counter."""
    pass