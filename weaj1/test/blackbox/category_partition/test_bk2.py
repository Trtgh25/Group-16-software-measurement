from datetime import datetime
from unittest import TestCase
from bookings.booking import BookingManager


class TestBK2Category(TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.now = datetime(2027, 1, 1, 10, 0)
        self.start = "2027-01-05 10:00"
        self.end = "2027-01-05 15:00"

    def check_window(self, start, end):
        return self.manager.validate_booking_window(
            start, end, now=self.now
        )

    # Test Case 1
    def test_missing_start(self):
        result = self.check_window("", self.end)
        self.assertEqual(result, (False, "Booking dates and times are required"))

    # Test Case 2
    def test_malformed_start(self):
        result = self.check_window("05/01/2027", self.end)
        self.assertEqual(result, (False, "Invalid date or time format"))

    # Test Case 3
    def test_past_start(self):
        result = self.check_window("2026-12-31 10:00", self.end)
        self.assertEqual(result, (False, "Booking cannot start in the past"))

    # Test Case 4
    def test_missing_end(self):
        result = self.check_window(self.start, "")
        self.assertEqual(result, (False, "Booking dates and times are required"))

    # Test Case 5
    def test_malformed_end(self):
        result = self.check_window(self.start, "invalid")
        self.assertEqual(result, (False, "Invalid date or time format"))

    # Test Case 6
    def test_end_before_start(self):
        result = self.check_window(self.start, "2027-01-05 09:00")
        self.assertEqual(result, (False, "End time must be after start time"))

    # Test Case 7
    def test_equal_times(self):
        result = self.check_window(self.start, self.start)
        self.assertEqual(result, (False, "End time must be after start time"))

    # Test Case 8
    def test_short_duration(self):
        result = self.check_window(self.start, "2027-01-05 10:10")
        self.assertEqual(result, (False, "Booking must last at least 30 minutes"))

    # Test Case 9
    def test_long_duration(self):
        result = self.check_window(self.start, "2027-01-15 10:00")
        self.assertEqual(result, (False, "Booking cannot exceed 7 days"))

    # Test Case 10
    def test_advance_booking(self):
        result = self.check_window(
            "2027-02-15 10:00", "2027-02-15 15:00"
        )
        self.assertEqual(result, (False, "Booking cannot start more than 30 days in advance"))

    # Test Case 11
    def test_valid_window(self):
        result = self.check_window(self.start, self.end)
        self.assertEqual(result, (True, "Valid booking period"))