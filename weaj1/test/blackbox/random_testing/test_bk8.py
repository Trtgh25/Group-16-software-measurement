import random
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from bookings.booking import BookingManager


class TestBK8Random(unittest.TestCase):

    def test_random_collections(self):
        rng = random.Random(18)

        start = datetime(2027, 1, 10, 10)
        fmt = "%Y-%m-%d %H:%M"

        with patch("bookings.booking.datetime", wraps=datetime) as clock:
            for case in range(40):

                # Generate random collection details
                minutes = rng.randint(-20, 60)
                miles = rng.randint(0, 150000)
                vehicle = rng.choice(["V001", "V003"])

                with self.subTest(case=case, minutes=minutes, vehicle=vehicle):
                    manager = BookingManager()

                    manager.vehicles[vehicle]["mileage"] = miles

                    clock.now.return_value = start - timedelta(days=1)

                    key = manager.create_booking(
                        "M001", vehicle,
                        start.strftime(fmt), "2027-01-10 12:00"
                    )

                    self.assertIn(key, manager.bookings)

                    now = start + timedelta(minutes=minutes)
                    clock.now.return_value = now

                    with patch.dict("sys.modules", {"pricing": None}):
                        result = manager.process_collection(key, "M001")

                    booking = manager.bookings[key]

                    # Early collection
                    if minutes < 0:
                        self.assertEqual(
                            result, "Too early to collect vehicle"
                        )
                        self.assertEqual(booking["status"], "confirmed")

                    # Valid collection
                    elif minutes <= 30:
                        self.assertEqual(result, key)
                        self.assertEqual(booking["status"], "active")
                        self.assertEqual(booking["start_mileage"], miles)
                        self.assertEqual(
                            booking["collected_at"], now.strftime(fmt)
                        )

                    # Missed collection
                    else:
                        self.assertEqual(booking["status"], "no_show")
                        self.assertEqual(
                            booking["billing_status"], "pending"
                        )

                    # Check vehicle release
                    clash = manager.check_booking_clash(
                        vehicle, "2027-01-10 11:15", "2027-01-10 11:45"
                    )

                    self.assertEqual(clash, minutes <= 30)