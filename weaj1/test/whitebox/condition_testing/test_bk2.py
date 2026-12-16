from datetime import datetime
from unittest import TestCase
from bookings.booking import BookingManager


class TestBK2Conditions(TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.now = datetime(2027, 1, 1, 10, 0)
        self.start = "2027-01-05 10:00"
        self.end = "2027-01-05 15:00"

    def check_window(self, start, end):
        return self.manager.validate_booking_window(
            start, end, now=self.now
        )

    # Check missing input conditions
    def test_both_missing(self):
        result = self.check_window("", "")
        self.assertEqual(result, (False, "Booking dates and times are required"))

    def test_start_missing(self):
        result = self.check_window("", self.end)
        self.assertEqual(result, (False, "Booking dates and times are required"))

    def test_end_missing(self):
        result = self.check_window(self.start, "")
        self.assertEqual(result, (False, "Booking dates and times are required"))

    # Check formatting conditions
    def test_incorrect_start_format(self):
        result = self.check_window("2027-1-05 10:00", self.end)
        self.assertEqual(result, (False, "Invalid date or time format"))

    def test_incorrect_end_format(self):
        result = self.check_window(self.start, "2027-1-05 15:00")
        self.assertEqual(result, (False, "Invalid date or time format"))

    # Check time conditions
    def test_start_in_past(self):
        result = self.check_window("2026-12-31 10:00", self.end)
        self.assertFalse(result[0])

    def test_end_equals_start(self):
        result = self.check_window(self.start, self.start)
        self.assertFalse(result[0])

    def test_below_minimum_duration(self):
        result = self.check_window(self.start, "2027-01-05 10:20")
        self.assertFalse(result[0])

    def test_above_maximum_duration(self):
        result = self.check_window(self.start, "2027-01-14 10:00")
        self.assertFalse(result[0])

    def test_exceeds_advance_limit(self):
        result = self.check_window(
            "2027-02-10 10:00", "2027-02-10 15:00"
        )
        self.assertFalse(result[0])

    def test_all_conditions_valid(self):
        result = self.check_window(self.start, self.end)
        self.assertTrue(result[0])