# VF3 Change vehicle status - specification-based testing
# Techniques: equivalence partitioning and boundary value analysis

import unittest

from fleet.change_status import change_status

STATUSES = ["available", "booked", "in_maintenance", "out_of_service", "retired"]

# From the acceptance criteria: which changes are allowed (without inspection rules)
ALLOWED = {
    "available": {"booked", "in_maintenance", "out_of_service", "retired"},
    "booked": {"available", "out_of_service", "retired"},
    "in_maintenance": {"available", "out_of_service"},
    "out_of_service": {"available", "booked", "in_maintenance", "retired"},
    "retired": set(),
}


class changeStatusSpecTests(unittest.TestCase):

    # Every pair of statuses (5 x 5 = 25) checked against the table above
    def testAllPairs(self):
        for current in STATUSES:
            for new in STATUSES:
                if current == new:
                    continue
                with self.subTest(current=current, new=new):
                    result = change_status(current, new, True)
                    expected = "allowed" if new in ALLOWED[current] else "rejected"
                    self.assertEqual(result["result"], expected)

    # Changing to the same status is rejected
    def testSameStatus(self):
        for status in STATUSES:
            with self.subTest(status=status):
                self.assertEqual(change_status(status, status, True)["result"], "rejected")

    # Retired is final: nothing can leave it
    def testRetiredIsFinal(self):
        for new in STATUSES:
            if new != "retired":
                with self.subTest(new=new):
                    self.assertEqual(change_status("retired", new, True)["result"], "rejected")

    # Out of service to available needs an inspection
    def testInspectionNeeded(self):
        self.assertEqual(change_status("out_of_service", "available", False)["result"], "rejected")
        self.assertEqual(change_status("out_of_service", "available", None)["result"], "rejected")
        self.assertEqual(change_status("out_of_service", "available", "yes")["result"], "rejected")
        self.assertEqual(change_status("out_of_service", "available", True)["result"], "allowed")

    # Inspection is not needed for other changes
    def testInspectionNotNeededElsewhere(self):
        self.assertEqual(change_status("available", "booked", False)["result"], "allowed")
        self.assertEqual(change_status("in_maintenance", "available", False)["result"], "allowed")

    # The new status is returned in tidy form
    def testNewStatusReturned(self):
        self.assertEqual(change_status("available", "booked", False)["new_status"], "booked")

    # Text is tidied: capitals, spaces around it and spaces instead of underscores
    def testTidyText(self):
        self.assertEqual(change_status(" Available ", "OUT OF SERVICE", False)["result"], "allowed")
        self.assertEqual(change_status("In Maintenance", "Available", False)["result"], "allowed")

    # Invalid partitions: unknown or missing statuses
    def testUnknownStatuses(self):
        cases = [("flying", "available"), ("available", "flying"), ("", "booked"),
                 (None, "booked"), ("available", None), (5, "available"), ("x", "y")]
        for current, new in cases:
            with self.subTest(current=current, new=new):
                self.assertEqual(change_status(current, new, True)["result"], "invalid")


if __name__ == "__main__":
    unittest.main()
