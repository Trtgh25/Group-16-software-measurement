from datetime import datetime
from unittest import TestCase
from bookings.booking import BookingManager


class TestBK2Equivalence(TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.now = datetime(2027, 1, 1, 10, 0)

    def check_window(self, start, end):
        return self.manager.validate_booking_window(
            start, end, now=self.now
        )

    def test_valid_booking(self):
        result = self.check_window(
            "2027-01-05 10:00", "2027-01-05 15:00"
        )
        self.assertEqual(result, (True, "Valid booking period"))

    def test_missing_start(self):
        result = self.check_window("", "2027-01-05 15:00")
        self.assertEqual(result, (False, "Booking dates and times are required"))

    def test_missing_end(self):
        result = self.check_window("2027-01-05 10:00", "")
        self.assertEqual(result, (False, "Booking dates and times are required"))

    def test_invalid_format(self):
        result = self.check_window(
            "05/01/2027 10:00", "2027-01-05 15:00"
        )
        self.assertEqual(result, (False, "Invalid date or time format"))

    def test_past_booking(self):
        result = self.check_window(
            "2026-12-20 10:00", "2026-12-20 15:00"
        )
        self.assertEqual(result, (False, "Booking cannot start in the past"))

    def test_end_before_start(self):
        result = self.check_window(
            "2027-01-05 15:00", "2027-01-05 10:00"
        )
        self.assertEqual(result, (False, "End time must be after start time"))

    def test_too_short(self):
        result = self.check_window(
            "2027-01-05 10:00", "2027-01-05 10:15"
        )
        self.assertEqual(result, (False, "Booking must last at least 30 minutes"))

    def test_too_long(self):
        result = self.check_window(
            "2027-01-05 10:00", "2027-01-15 10:00"
        )
        self.assertEqual(result, (False, "Booking cannot exceed 7 days"))

    def test_too_far_ahead(self):
        result = self.check_window(
            "2027-03-05 10:00", "2027-03-05 15:00"
        )
        self.assertEqual(result, (False, "Booking cannot start more than 30 days in advance"))