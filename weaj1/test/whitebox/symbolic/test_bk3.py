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

    def test_invalid_vehicle_paths(self):
        for path, vehicle in [("P9", None), ("P10", "V999")]:
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, "Vehicle not found"):
                    self.manager.check_booking_clash(
                        vehicle,
                        self.booking["start_time"],
                        self.booking["end_time"]
                    )

    def test_invalid_time_paths(self):
        # P11: requested start cannot be parsed
        with self.assertRaisesRegex(
            ValueError, "Invalid date or time format"
        ):
            self.clash("25:00", "13:00")

        # P12: requested end equals start
        with self.assertRaisesRegex(
            ValueError, "End time must be after start time"
        ):
            self.clash("11:00", "11:00")

    def test_invalid_stored_period(self):
        # P13: existing booking ends before it starts
        self.manager.bookings["B1"] = {
            **self.booking, "end_time": "2027-01-10 09:00"
        }

        with self.assertRaisesRegex(
            ValueError, "Invalid stored booking period"
        ):
            self.clash()