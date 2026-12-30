import random
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from bookings.booking import BookingManager


class TestBK9Random(unittest.TestCase):

    @patch("bookings.booking.datetime", wraps=datetime)
    def test_random_returns(self, clock):
        rng = random.Random(19)
        start = datetime(2027, 1, 10, 10)

        for case in range(40):
            miles = rng.randint(-100, 300)
            minutes = rng.randint(-30, 240)

            with self.subTest(case=case, miles=miles, minutes=minutes):
                manager = BookingManager()
                clock.now.return_value = start - timedelta(days=1)
                key = manager.create_booking(
                    "M001", "V001", "2027-01-10 10:00", "2027-01-10 12:00"
                )

                clock.now.return_value = start
                self.assertEqual(manager.process_collection(key, "M001"), key)

                clock.now.return_value = start + timedelta(minutes=minutes)
                result = manager.process_return(key, "V001", 15000 + miles)
                booking = manager.bookings[key]
                vehicle = manager.vehicles["V001"]

                if miles < 0 or minutes < 0:
                    expected = ("Mileage cannot decrease" if miles < 0
                                else "Return cannot be before collection")
                    self.assertEqual(result, expected)
                    self.assertEqual(booking["status"], "active")
                    self.assertEqual(vehicle["mileage"], 15000)
                else:
                    self.assertEqual(result, key)
                    self.assertEqual(booking["status"], "completed")
                    self.assertEqual(booking["miles_driven"], miles)
                    self.assertEqual(booking["late_return"], minutes > 120)
                    self.assertEqual(vehicle["mileage"], 15000 + miles)