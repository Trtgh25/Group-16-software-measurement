"""BK3 concolic cases derived manually from an overlapping request."""
from unittest import TestCase

from bookings.booking import BookingManager


class TestBK3Concolic(TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.day = "2027-01-10 "
        self.manager.bookings["B1"] = {
            "vehicle_id": "V001",
            "status": "confirmed",
            "start_time": self.day + "10:00",
            "end_time": self.day + "12:00"
        }

    def clash(self, start="11:00", end="13:00"):
        return self.manager.check_booking_clash(
            "V001", self.day + start, self.day + end
        )

    def test_seed_and_time_flips(self):
        # C01: start < 12:00 and end > 10:00
        self.assertTrue(self.clash())

        # C02: keep start < 12:00, reverse end > 10:00
        self.assertFalse(self.clash("09:00", "10:00"))

        # C03: reverse start < 12:00
        self.assertFalse(self.clash("12:00", "13:00"))

    def test_record_flips(self):
        seed = self.manager.bookings["B1"]

        for case, change in [
            ("C04", {"status": "cancelled"}),
            ("C05", {"status": "completed"}),
            ("C06", {"vehicle_id": "V002"}),
        ]:
            with self.subTest(case=case):
                self.manager.bookings["B1"] = {**seed, **change}
                self.assertFalse(self.clash())

    def test_loop_flip(self):
        # C07: Repeat C03 with another record to examine
        self.manager.bookings["B2"] = {
            **self.manager.bookings["B1"],
            "start_time": self.day + "12:00",
            "end_time": self.day + "14:00"
        }
        self.assertTrue(self.clash("12:00", "13:00"))

    def test_vehicle_flips(self):
        # C08 and C09: change the requested vehicle from C01
        for case, vehicle in [("C08", None), ("C09", "V999")]:
            with self.subTest(case=case):
                with self.assertRaisesRegex(ValueError, "Vehicle not found"):
                    self.manager.check_booking_clash(
                        vehicle, self.day + "11:00", self.day + "13:00"
                    )

    def test_requested_time_flips(self):
        # C10: invalid end time format
        with self.assertRaisesRegex(
            ValueError, "Invalid date or time format"
        ):
            self.clash(end="13:60")

        # C11: end time equals start time
        with self.assertRaisesRegex(
            ValueError, "End time must be after start time"
        ):
            self.clash(end="11:00")

    def test_stored_time_flip(self):
        # C12: existing booking has zero duration
        booking = self.manager.bookings["B1"]
        booking["end_time"] = booking["start_time"]

        with self.assertRaisesRegex(
            ValueError, "Invalid stored booking period"
        ):
            self.clash()