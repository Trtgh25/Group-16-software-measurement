# VF3 Change vehicle status - concolic testing
# Start from a concrete seed input, record the path it takes, then negate one
# condition on that path at a time and solve for a new concrete input.

import unittest

from fleet.change_status import change_status


class changeStatusConcolicTests(unittest.TestCase):

    # C01 seed: available -> booked, inspection False
    # Path: C, N known; C != N; C != retired; not (C = in_maintenance and ...);
    # not (C = booked and N = in_maintenance); not (C = out_of_service and N = available)
    def testC01Seed(self):
        self.assertEqual(change_status("available", "booked", False)["result"], "allowed")

    # C02 flip "C = out_of_service and N = available" -> C = out_of_service, N = available
    def testC02FlipOutOfService(self):
        self.assertEqual(change_status("out_of_service", "available", False)["result"], "rejected")

    # C03 from C02 flip "I is not True" -> I = True
    def testC03FlipInspection(self):
        self.assertEqual(change_status("out_of_service", "available", True)["result"], "allowed")

    # C04 flip "C = booked and N = in_maintenance" -> C = booked, N = in_maintenance
    def testC04FlipBooked(self):
        self.assertEqual(change_status("booked", "in_maintenance", False)["result"], "rejected")

    # C05 flip "C = in_maintenance and N not allowed" -> C = in_maintenance, N = booked
    def testC05FlipMaintenance(self):
        self.assertEqual(change_status("in_maintenance", "booked", False)["result"], "rejected")

    # C06 from C05 flip "N not allowed" -> N = available
    def testC06FlipMaintenanceTarget(self):
        self.assertEqual(change_status("in_maintenance", "available", False)["result"], "allowed")

    # C07 flip "C != retired" -> C = retired
    def testC07FlipRetired(self):
        self.assertEqual(change_status("retired", "booked", False)["result"], "rejected")

    # C08 flip "C != N" -> C = N
    def testC08FlipSame(self):
        self.assertEqual(change_status("booked", "booked", False)["result"], "rejected")

    # C09 flip "N is known" -> N = unknown text
    def testC09FlipNewKnown(self):
        self.assertEqual(change_status("available", "parked", False)["result"], "invalid")

    # C10 flip "C is known" -> C = unknown text
    def testC10FlipCurrentKnown(self):
        self.assertEqual(change_status("parked", "booked", False)["result"], "invalid")

    # C11 flip "C = booked" in the booked rule -> booked going to another status
    def testC11FlipBookedTarget(self):
        self.assertEqual(change_status("booked", "available", False)["result"], "allowed")


if __name__ == "__main__":
    unittest.main()
