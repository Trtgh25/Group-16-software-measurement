from datetime import datetime, timedelta
from unittest import TestCase
from bookings.booking import BookingManager


class TestBK2Boundary(TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.now = datetime(2027, 1, 1, 10, 0)
        self.start = self.now + timedelta(days=1)

    def check_window(self, start, end):
        valid, message = self.manager.validate_booking_window(
            start.strftime("%Y-%m-%d %H:%M"),
            end.strftime("%Y-%m-%d %H:%M"),
            now=self.now
        )
        return valid

    # Minimum booking duration
    def test_29_minutes(self):
        end = self.start + timedelta(minutes=29)
        self.assertFalse(self.check_window(self.start, end))

    def test_30_minutes(self):
        end = self.start + timedelta(minutes=30)
        self.assertTrue(self.check_window(self.start, end))

    def test_31_minutes(self):
        end = self.start + timedelta(minutes=31)
        self.assertTrue(self.check_window(self.start, end))

    # Maximum booking duration
    def test_below_7_days(self):
        end = self.start + timedelta(days=7, minutes=-1)
        self.assertTrue(self.check_window(self.start, end))

    def test_7_days(self):
        end = self.start + timedelta(days=7)
        self.assertTrue(self.check_window(self.start, end))

    def test_above_7_days(self):
        end = self.start + timedelta(days=7, minutes=1)
        self.assertFalse(self.check_window(self.start, end))

    # Advance booking limit
    def test_below_30_days(self):
        start = self.now + timedelta(days=30, minutes=-1)
        end = start + timedelta(hours=1)
        self.assertTrue(self.check_window(start, end))

    def test_30_days(self):
        start = self.now + timedelta(days=30)
        end = start + timedelta(hours=1)
        self.assertTrue(self.check_window(start, end))

    def test_above_30_days(self):
        start = self.now + timedelta(days=30, minutes=1)
        end = start + timedelta(hours=1)
        self.assertFalse(self.check_window(start, end))