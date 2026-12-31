from datetime import datetime, timedelta
from random import Random
from unittest import TestCase
from unittest.mock import Mock, patch
from decimal import Decimal
from copy import deepcopy
from bookings.booking import BookingManager


class TestBK5Random(TestCase):

    def setUp(self):
        self.start = (datetime.now() + timedelta(days=2)).replace(
            second=0, microsecond=0
        )

        pricing = Mock()
        pricing.calcTimeCharge.return_value = {
            "timeCharge": Decimal("20.00")
        }

        pricing_patch = patch.dict("sys.modules", {"pricing": pricing})
        pricing_patch.start()
        self.addCleanup(pricing_patch.stop)

    def at(self, minutes):
        return (self.start + timedelta(minutes=minutes)).strftime(
            "%Y-%m-%d %H:%M"
        )

    def test_random_modifications(self):
        rng = Random(3095)

        for i in range(40):

            # Create a fresh booking for each case
            manager = BookingManager()

            booking_id = manager.create_booking(
                "M001", "V001", self.at(0), self.at(120)
            )

            original = deepcopy(manager.bookings)

            # Generate random booking changes
            vehicle = rng.choice(["V001", "V002", "V003", "V999"])
            start = rng.randint(0, 240)
            duration = rng.randint(1, 240)
            end = start + duration

            changes = {
                "vehicle_id": vehicle,
                "start_time": self.at(start),
                "end_time": self.at(end)
            }

            with self.subTest(i=i, vehicle=vehicle, duration=duration):

                result = manager.modify_booking(
                    booking_id, "M001", changes
                )

                if duration < 30:
                    self.assertEqual(
                        result, "Booking must last at least 30 minutes"
                    )

                elif vehicle == "V999":
                    self.assertEqual(result, "Vehicle not found")

                elif vehicle == "V002":
                    self.assertEqual(result, "Vehicle is unavailable")

                else:
                    self.assertEqual(result, booking_id)

                    updated = manager.bookings[booking_id]

                    self.assertEqual(updated["vehicle_id"], vehicle)
                    self.assertEqual(updated["start_time"], self.at(start))
                    self.assertEqual(updated["end_time"], self.at(end))
                    self.assertEqual(len(manager.bookings), 1)

                # make sure failed changes leave records unchanged
                if result != booking_id:
                    self.assertEqual(manager.bookings, original)