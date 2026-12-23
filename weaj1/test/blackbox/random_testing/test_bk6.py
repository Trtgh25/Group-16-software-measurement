import unittest
import random
from copy import deepcopy
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK6Random(unittest.TestCase):

    def test_random_cancellations(self):
        rng = random.Random(16)

        for i in range(40):
            with self.subTest(case=i):
                manager = BookingManager()

                # Generate random booking details
                hours = rng.randint(1, 600)
                duration = rng.randint(1, 24)

                start = datetime.now() + timedelta(hours=hours)
                end = start + timedelta(hours=duration)

                fmt = "%Y-%m-%d %H:%M"

                vehicle = rng.choice(["V001", "V003"])

                booking_id = manager.create_booking(
                    "M001", vehicle,
                    start.strftime(fmt),
                    end.strftime(fmt)
                )

                self.assertIn(booking_id, manager.bookings)

                # Random ownership and booking status
                member = rng.choice(["M001", "M001", "M002"])

                status = rng.choice([
                    "confirmed",
                    "confirmed",
                    "cancelled",
                    "completed",
                    "active"
                ])

                manager.bookings[booking_id]["status"] = status

                original = deepcopy(manager.bookings)

                # Mock pricing
                pricing = Mock()

                pricing.calcTimeCharge.return_value = {
                    "timeCharge": Decimal("20.00")
                }

                pricing.calcCancelFee.return_value = {
                    "feeAmt": Decimal("5.00"),
                    "feePct": 25
                }

                with patch.dict("sys.modules", {"pricing": pricing}):
                    result = manager.cancel_booking(
                        booking_id, member
                    )

                # Check expected outcome
                if member != "M001":
                    self.assertEqual(
                        result, "You cannot cancel this booking"
                    )
                    self.assertEqual(manager.bookings, original)

                elif status != "confirmed":
                    self.assertEqual(
                        result,
                        "Only confirmed bookings can be cancelled"
                    )
                    self.assertEqual(manager.bookings, original)

                else:
                    booking = manager.bookings[booking_id]

                    self.assertEqual(result, booking_id)
                    self.assertEqual(booking["status"], "cancelled")
                    self.assertIn("cancelled_at", booking)
                    self.assertEqual(
                        booking["cancellation_fee"],
                        Decimal("5.00")
                    )
                    pricing.calcCancelFee.assert_called_once()

                self.assertEqual(len(manager.bookings), 1)


if __name__ == "__main__":
    unittest.main()