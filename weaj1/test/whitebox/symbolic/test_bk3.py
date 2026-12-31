"""BK3 manual symbolic tests for booking clashes."""
from unittest import TestCase

from bookings.booking import BookingManager


class TestBK3Symbolic(TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.booking = {
            "vehicle_id": "V001",
            "status": "confirmed",
            "start_time": "2027-01-10 10:00",
            "end_time": "2027-01-10 12:00"
        }

    def clash(self, start="11:00", end="13:00"):
        return self.manager.check_booking_clash(
            "V001", "2027-01-10 " + start, "2027-01-10 " + end
        )

    def test_empty_bookings(self):
        # P1: No records to examine
        self.assertFalse(self.clash())

    def test_ignored_bookings(self):
        # P2: Different vehicle
        # P3 and P4: Excluded status
        for path, changes in [
            ("P2", {"vehicle_id": "V002"}),
            ("P3", {"status": "cancelled"}),
            ("P4", {"status": "completed"}),
        ]:
            with self.subTest(path=path):
                self.manager.bookings["B1"] = {**self.booking, **changes}
                self.assertFalse(self.clash())

    def test_overlap_conditions(self):
        self.manager.bookings["B1"] = self.booking

        # S and E are the requested start and end

        # P5: S >= 12:00
        self.assertFalse(self.clash("12:00", "13:00"))

        # P6: S < 12:00 and E <= 10:00
        self.assertFalse(self.clash("09:00", "10:00"))

        # P7: S < 12:00 and E > 10:00
        self.assertTrue(self.clash("11:00", "13:00"))

    def test_later_clash(self):
        # P8: Skip a cancelled record, then find a clash
        self.manager.bookings["B1"] = {
            **self.booking, "status": "cancelled"
        }
        self.manager.bookings["B2"] = self.booking
        self.assertTrue(self.clash())