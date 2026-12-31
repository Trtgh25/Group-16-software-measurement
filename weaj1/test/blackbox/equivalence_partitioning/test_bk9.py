import unittest
from datetime import datetime
from unittest.mock import patch

from bookings.booking import BookingManager


class TestBK9Equivalence(unittest.TestCase):

    def setUp(self):
        self.manager = BookingManager()
        clock_patch = patch("bookings.booking.datetime", wraps=datetime)
        clock = clock_patch.start()
        self.addCleanup(clock_patch.stop)

        clock.now.return_value = datetime(2027, 1, 9, 10)
        self.key = self.manager.create_booking(
            "M001", "V001", "2027-01-10 10:00", "2027-01-10 12:00"
        )

        clock.now.return_value = datetime(2027, 1, 10, 10)
        self.assertEqual(self.manager.process_collection(self.key, "M001"), self.key)
        self.booking = self.manager.bookings[self.key]
        clock.now.return_value = datetime(2027, 1, 10, 11, 30)

    def check_rejected(self, key, vehicle, mileage, expected):
        before = self.booking.copy()
        result = self.manager.process_return(key, vehicle, mileage)
        self.assertEqual(result, expected)
        self.assertEqual(self.manager.bookings[self.key], before)
        self.assertEqual(self.manager.vehicles["V001"]["mileage"], 15000)

    def test_invalid_booking(self):
        for key in (None, "unknown"):
            with self.subTest(key=key):
                self.check_rejected(key, "V001", 15030, "Booking not found")

    def test_invalid_vehicle(self):
        for vehicle in (None, "V999"):
            with self.subTest(vehicle=vehicle):
                self.check_rejected(self.key, vehicle, 15030, "Vehicle not found")

    def test_wrong_vehicle(self):
        self.check_rejected(self.key, "V003", 15030, "Vehicle does not match booking")

    def test_inactive_booking(self):
        for status in ("confirmed", "cancelled", "completed", "no_show"):
            with self.subTest(status=status):
                self.booking["status"] = status
                self.check_rejected(
                    self.key, "V001", 15030, "Only active bookings can be returned"
                )

    def test_invalid_mileage(self):
        for mileage in (None, "15030", 15030.5, True, -50):
            with self.subTest(mileage=mileage):
                self.check_rejected(self.key, "V001", mileage, "Invalid return mileage")

    def test_valid_return(self):
        result = self.manager.process_return(self.key, "V001", 15030)
        self.assertEqual(result, self.key)
        self.assertEqual(self.booking["status"], "completed")
        self.assertEqual(self.booking["miles_driven"], 30)
        self.assertEqual(self.manager.vehicles["V001"]["mileage"], 15030)
        self.assertFalse(self.booking["late_return"])