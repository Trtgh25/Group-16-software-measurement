# VF3 Change vehicle status - symbolic execution testing
# Symbolic inputs: C current status, N new status, I inspection flag (after tidying C and N).
# Each test covers one feasible path of the symbolic execution tree, with its path condition above it.

import unittest

from fleet.change_status import change_status


class changeStatusSymbolicTests(unittest.TestCase):

    # P1: C not in STATUSES OR N not in STATUSES
    def testP1Unknown(self):
        self.assertEqual(change_status("flying", "available", True)["result"], "invalid")
        self.assertEqual(change_status("available", None, True)["result"], "invalid")

    # P2: C and N known AND C = N
    def testP2Same(self):
        self.assertEqual(change_status("available", "available", True)["result"], "rejected")

    # P3: C != N AND C = retired
    def testP3Retired(self):
        self.assertEqual(change_status("retired", "booked", True)["result"], "rejected")

    # P4: C != N AND C != retired AND C = in_maintenance AND N not in (available, out_of_service)
    def testP4MaintenanceBadTarget(self):
        self.assertEqual(change_status("in_maintenance", "retired", True)["result"], "rejected")

    # P5: C = booked AND N = in_maintenance (C is not retired or in maintenance)
    def testP5BookedToMaintenance(self):
        self.assertEqual(change_status("booked", "in_maintenance", True)["result"], "rejected")

    # P6: C = out_of_service AND N = available AND I is not True
    def testP6NoInspection(self):
        self.assertEqual(change_status("out_of_service", "available", False)["result"], "rejected")

    # P7: C = out_of_service AND N = available AND I is True
    def testP7WithInspection(self):
        self.assertEqual(change_status("out_of_service", "available", True)["result"], "allowed")

    # P8: none of the rejecting conditions hold (e.g. C = available, N = booked)
    def testP8OtherAllowed(self):
        self.assertEqual(change_status("available", "booked", False)["result"], "allowed")
        self.assertEqual(change_status("in_maintenance", "out_of_service", False)["result"], "allowed")


if __name__ == "__main__":
    unittest.main()
