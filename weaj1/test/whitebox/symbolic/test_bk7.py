"""BK7 manually derived symbolic paths for the waiting list."""

from datetime import datetime
from unittest import TestCase
from unittest.mock import patch

from bookings.booking import BookingManager


class TestBK7Symbolic(TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.start = "2027-01-02 10:00"
        self.end = "2027-01-02 11:00"

        self.clock = self.enterContext(
            patch("bookings.booking.datetime", wraps=datetime)
        )
        self.clock.now.return_value = datetime(2027, 1, 1, 10)

    def join(self, member="M001", vehicle="V002", end=None):
        return self.manager.manage_waiting_list(
            member, vehicle, self.start,
            end if end is not None else self.end
        )

    def ids(self):
        return [
            r["request_id"] for r in self.manager.waiting_list
        ]

    def test_validation(self):
        cases = [
            ("P1", {"member": None}, "Member not found"),
            ("P2", {"member": "M999"}, "Member not found"),
            ("P3", {"member": "M002"},
             "Member is not eligible to book"),
            ("P4", {"vehicle": None}, "Vehicle not found"),
            ("P5", {"vehicle": "V999"}, "Vehicle not found"),
            ("P6", {"end": self.start},
             "End time must be after start time"),
            ("P7", {"vehicle": "V001"},
             "Vehicle is available for this period")
        ]

        for path, inputs, error in cases:
            with self.subTest(path=path):
                self.assertEqual(self.join(**inputs), error)
                self.assertEqual(self.ids(), [])

    def test_join_and_duplicate(self):
        # P8: successful waiting list request
        first = self.join()
        self.assertEqual(self.ids(), [first])

        # P9: identical request
        self.assertEqual(self.join(), "Already on the waiting list")
        self.assertEqual(self.ids(), [first])

        # P10: different end time
        second = self.join(end="2027-01-02 12:00")

        self.assertNotEqual(first, second)
        self.assertEqual(self.ids(), [first, second])

    def test_clash(self):
        # P11: available vehicle with an overlapping booking
        self.manager.bookings["B1"] = {
            "vehicle_id": "V001",
            "status": "confirmed",
            "start_time": self.start,
            "end_time": self.end
        }

        rid = self.join(vehicle="V001")
        self.manager.notify_waiting_members()

        self.assertEqual(self.ids(), [rid])
        self.assertEqual(self.manager.notifications, [])

    def test_leave(self):
        rid = self.join()
        leave = self.manager.leave_waiting_list

        # P12: unknown request
        self.assertEqual(
            leave("M001", "unknown"), "Waiting request not found"
        )

        # P13: incorrect owner
        self.assertEqual(
            leave("M002", rid), "You cannot remove this request"
        )
        self.assertEqual(self.ids(), [rid])

        # P14: successful removal
        self.assertEqual(leave("M001", rid), rid)
        self.assertEqual(self.ids(), [])

    def test_expiry(self):
        # P15: remove expired requests and retain future requests
        self.join()

        self.start = "2027-01-02 10:01"
        later = self.join()

        self.clock.now.return_value = datetime(2027, 1, 2, 10)
        self.manager.remove_expired_requests()

        self.assertEqual(self.ids(), [later])

    def test_notifications(self):
        self.manager.members["M003"] = {"eligible": True}

        first = self.join()
        second = self.join(member="M003")

        # P16: vehicle unavailable
        self.manager.notify_waiting_members()
        self.assertEqual(self.ids(), [first, second])

        # P17: vehicle missing
        with patch.dict(self.manager.vehicles):
            del self.manager.vehicles["V002"]
            self.manager.notify_waiting_members()
            self.assertEqual(self.ids(), [first, second])

        self.assertEqual(self.manager.notifications, [])

        # P18: vehicle available, notify in joining order
        self.manager.vehicles["V002"]["available"] = True
        self.manager.notify_waiting_members()

        self.assertEqual(self.ids(), [])

        sent = [
            n["request_id"] for n in self.manager.notifications
        ]

        self.assertEqual(sent, [first, second])