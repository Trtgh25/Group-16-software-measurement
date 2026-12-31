import unittest
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK8Condition(unittest.TestCase):

    def setUp(self):
        self.m = BookingManager()
        self.start = datetime(2027, 1, 10, 10)

        clock = patch("bookings.booking.datetime", wraps=datetime)
        self.clock = clock.start()
        self.addCleanup(clock.stop)

        self.clock.now.return_value = self.start - timedelta(days=1)

        self.key = self.m.create_booking(
            "M001", "V001", "2027-01-10 10:00", "2027-01-10 12:00"
        )

        self.assertIn(self.key, self.m.bookings)

        self.clock.now.return_value = self.start + timedelta(minutes=45)

        self.pricing = Mock()

        modules = patch.dict("sys.modules", {"pricing": self.pricing})
        modules.start()
        self.addCleanup(modules.stop)

    # Vehicle existence and availability conditions
    def test_vehicle_conditions(self):
        self.clock.now.return_value = self.start

        cases = [
            (None, "Vehicle is unavailable"),
            ({"available": False}, "Vehicle is unavailable"),
            ({"available": True, "mileage": 0}, self.key)
        ]

        for vehicle, expected in cases:
            with self.subTest(vehicle=vehicle):
                self.m.vehicles = (
                    {} if vehicle is None else {"V001": vehicle}
                )

                result = self.m.process_collection(self.key, "M001")

                self.assertEqual(result, expected)

        self.pricing.calcCancelFee.assert_not_called()

    # Existing price of zero
    def test_stored_zero_price(self):
        price = Decimal("0.00")

        self.m.bookings[self.key]["price"] = price
        self.pricing.calcCancelFee.return_value = {"feeAmt": price}

        self.m.process_collection(self.key, "M001")

        self.pricing.calcTimeCharge.assert_not_called()

        self.pricing.calcCancelFee.assert_called_once_with(
            price, self.start,
            self.clock.now.return_value, noShow=True
        )

        self.assertEqual(
            self.m.bookings[self.key]["no_show_fee"], price
        )

    # Missing vehicle when calculating charges
    def test_missing_vehicle_after_deadline(self):
        del self.m.vehicles["V001"]

        self.pricing.calcTimeCharge.side_effect = ValueError(
            "Unknown category"
        )

        self.m.process_collection(self.key, "M001")

        self.pricing.calcTimeCharge.assert_called_once_with(
            None, self.start, self.start + timedelta(hours=2)
        )

        self.pricing.calcCancelFee.assert_not_called()

        booking = self.m.bookings[self.key]

        self.assertEqual(booking["status"], "no_show")
        self.assertEqual(booking["billing_status"], "pending")
        self.assertEqual(booking["billing_error"], "Unknown category")

    # Billing failure and vehicle release
    def test_fee_failure_releases_slot(self):
        self.pricing.calcTimeCharge.return_value = {
            "timeCharge": Decimal("8.00")
        }

        self.pricing.calcCancelFee.side_effect = ValueError(
            "Fee unavailable"
        )

        self.m.process_collection(self.key, "M001")

        booking = self.m.bookings[self.key]

        self.assertEqual(booking["billing_status"], "pending")
        self.assertEqual(booking["billing_error"], "Fee unavailable")
        self.assertNotIn("no_show_fee", booking)

        self.assertFalse(self.m.check_booking_clash(
            "V001", "2027-01-10 11:00", "2027-01-10 12:00"
        ))