import unittest
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import patch

from bookings.booking import BookingManager

try:
    from pricing import calcMileageCharge, calcLateFee
except ImportError:
    calcLateFee = None


class TestBK9Boundary(unittest.TestCase):

    def check_return(self, seconds=7200, miles=0, error=None):
        manager = BookingManager()
        start = datetime(2027, 1, 10, 10)

        with patch("bookings.booking.datetime", wraps=datetime) as clock:
            clock.now.return_value = start - timedelta(days=1)
            key = manager.create_booking(
                "M001", "V001", "2027-01-10 10:00", "2027-01-10 12:00"
            )
            self.assertIn(key, manager.bookings)
            clock.now.return_value = start
            self.assertEqual(manager.process_collection(key, "M001"), key)

            clock.now.return_value = start + timedelta(seconds=seconds)
            result = manager.process_return(key, "V001", 15000 + miles)

        booking = manager.bookings[key]
        self.assertEqual(result, error or key)
        if error:
            self.assertEqual(booking["status"], "active")
            self.assertEqual(manager.vehicles["V001"]["mileage"], 15000)
        else:
            self.assertEqual(booking["status"], "completed")
            self.assertEqual(booking["miles_driven"], miles)
        return booking

    def test_starting_mileage(self):
        for miles in (-1, 0, 1):
            with self.subTest(miles=miles):
                error = "Mileage cannot decrease" if miles < 0 else None
                self.check_return(miles=miles, error=error)

    def test_collection_time(self):
        for seconds in (-1, 0, 1):
            with self.subTest(seconds=seconds):
                error = "Return cannot be before collection" if seconds < 0 else None
                self.check_return(seconds=seconds, error=error)

    def test_due_time(self):
        for offset in (-1, 0, 1):
            with self.subTest(offset=offset):
                booking = self.check_return(seconds=7200 + offset)
                self.assertEqual(booking["late_return"], offset > 0)

    @unittest.skipIf(calcLateFee is None, "PB6 pricing unavailable")
    def test_mileage_allowance(self):
        for miles, fee in [(19, "0.00"), (20, "0.00"), (21, "0.20")]:
            with self.subTest(miles=miles):
                booking = self.check_return(miles=miles)
                self.assertEqual(booking["mileage_charge"], Decimal(fee))

    @unittest.skipIf(calcLateFee is None, "PB6 pricing unavailable")
    def test_grace_period(self):
        for late, fee in [(899, "0.00"), (900, "0.00"), (901, "6.00")]:
            with self.subTest(seconds_late=late):
                booking = self.check_return(seconds=7200 + late)
                self.assertTrue(booking["late_return"])
                self.assertEqual(booking["late_fee"], Decimal(fee))