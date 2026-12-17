# VF3 Change vehicle status - branch-based testing
# One test per decision outcome so every branch is taken at least once

import unittest

from fleet.change_status import change_status


class changeStatusBranchTests(unittest.TestCase):

    # Branch 1 true via the current operand
    def testCurrentUnknown(self):
        self.assertEqual(change_status("flying", "available", True)["result"], "invalid")

    # Branch 1 true via the new operand
    def testNewUnknown(self):
        self.assertEqual(change_status("available", "flying", True)["result"], "invalid")

    # Branch 2 true: same status
    def testSameStatus(self):
        self.assertEqual(change_status("booked", "booked", True)["reason"],
                         "Vehicle already has that status.")

    # Branch 3 true: retired
    def testRetired(self):
        self.assertEqual(change_status("retired", "available", True)["reason"],
                         "A retired vehicle cannot change status.")

    # Branch 4 true: in maintenance to a status that is not allowed
    def testMaintenanceBadTarget(self):
        self.assertEqual(change_status("in_maintenance", "booked", True)["result"], "rejected")

    # Branch 4 false because current is not in maintenance (first operand false)
    def testNotInMaintenance(self):
        self.assertEqual(change_status("available", "booked", True)["result"], "allowed")

    # Branch 4 false with current in maintenance and a good target (second operand false)
    def testMaintenanceGoodTarget(self):
        self.assertEqual(change_status("in_maintenance", "available", True)["result"], "allowed")

    # Branch 5 true: booked to in maintenance
    def testBookedToMaintenance(self):
        self.assertEqual(change_status("booked", "in_maintenance", True)["reason"],
                         "A booked vehicle cannot go straight to in maintenance.")

    # Branch 5 false: booked but going somewhere else (first true, second false)
    def testBookedToAvailable(self):
        self.assertEqual(change_status("booked", "available", True)["result"], "allowed")

    # Branch 6 true and inner branch true: out of service to available with no inspection
    def testNoInspection(self):
        self.assertEqual(change_status("out_of_service", "available", False)["reason"],
                         "An inspection must be done before it becomes available.")

    # Branch 6 true and inner branch false: inspection done
    def testInspectionDone(self):
        self.assertEqual(change_status("out_of_service", "available", True)["result"], "allowed")

    # Branch 6 false because new is not available (first true, second false)
    def testOutOfServiceToBooked(self):
        self.assertEqual(change_status("out_of_service", "booked", False)["result"], "allowed")


if __name__ == "__main__":
    unittest.main()
