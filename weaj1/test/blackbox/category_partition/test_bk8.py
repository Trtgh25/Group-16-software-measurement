import unittest
from copy import deepcopy
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK8Category(unittest.TestCase):

    def setUp(self):
        clock = patch("bookings.booking.datetime", wraps=datetime)
        self.clock = clock.start()
        self.addCleanup(clock.stop)

        self.start = datetime(2027, 1, 10, 10)
        self.end = self.start + timedelta(hours=2)

    def prepare(self, minutes=15):
        self.m = BookingManager()

        self.clock.now.return_value = self.start - timedelta(days=1)

        self.key = self.m.create_booking(
            "M001", "V001", "2027-01-10 10:00", "2027-01-10 12:00"
        )

        self.assertIn(self.key, self.m.bookings)

        self.clock.now.return_value = (
            self.start + timedelta(minutes=minutes)
        )

    def reject(self, key, member, expected):
        before = deepcopy(self.m.bookings)

        self.assertEqual(
            self.m.process_collection(key, member), expected
        )

        self.assertEqual(self.m.bookings, before)

    # Test cases 1 to 5
    def test_ids(self):
        self.prepare()

        cases = [
            (1, None, "M001", "Booking not found"),
            (2, "B999", "M001", "Booking not found"),
            (3, self.key, None, "Member not found"),
            (4, self.key, "M999", "Member not found"),
            (5, self.key, "M002", "Member does not match booking")
        ]

        for frame, key, member, error in cases:
            with self.subTest(frame=frame):
                self.reject(key, member, error)

    # Test cases 6 to 9
    def test_status(self):
        statuses = ["cancelled", "completed", "active", "no_show"]

        for frame, status in enumerate(statuses, 6):
            with self.subTest(frame=frame):
                self.prepare()

                self.m.bookings[self.key]["status"] = status

                self.reject(
                    self.key, "M001",
                    "Only confirmed bookings can be collected"
                )

    # Test cases 10 and 11
    def test_time_and_vehicle(self):
        with self.subTest(frame=10):
            self.prepare(-10)

            self.reject(
                self.key, "M001", "Too early to collect vehicle"
            )

        with self.subTest(frame=11):
            self.prepare()

            self.m.vehicles["V001"]["available"] = False

            self.reject(
                self.key, "M001", "Vehicle is unavailable"
            )

    # Test cases 12 to 14
    def test_mileage(self):
        for frame, miles in [(12, None), (13, -1), (14, "invalid")]:
            with self.subTest(frame=frame):
                self.prepare()

                self.m.vehicles["V001"]["mileage"] = miles

                self.reject(
                    self.key, "M001", "Invalid starting mileage"
                )

    # Test cases 15 to 18
    def test_collection_and_pricing(self):
        cases = [
            (15, 15, True),
            (16, 15, False),
            (17, 45, True),
            (18, 45, False)
        ]

        for frame, minutes, available in cases:
            with self.subTest(frame=frame):
                self.prepare(minutes)

                pricing = Mock()
                fee = Decimal("8.00")

                pricing.calcTimeCharge.return_value = {
                    "timeCharge": fee
                }

                pricing.calcCancelFee.return_value = {
                    "feeAmt": fee
                }

                with patch.dict("sys.modules", {
                    "pricing": pricing if available else None
                }):
                    result = self.m.process_collection(
                        self.key, "M001"
                    )

                booking = self.m.bookings[self.key]

                if minutes == 15:
                    self.assertEqual(result, self.key)
                    self.assertEqual(booking["status"], "active")
                    self.assertEqual(booking["start_mileage"], 15000)
                    self.assertEqual(
                        booking["collected_at"], "2027-01-10 10:15"
                    )

                    pricing.calcCancelFee.assert_not_called()

                else:
                    self.assertEqual(result, "No show recorded")
                    self.assertEqual(booking["status"], "no_show")

                    if available:
                        pricing.calcCancelFee.assert_called_once_with(
                            fee, self.start,
                            self.clock.now.return_value,
                            noShow=True
                        )

                        self.assertEqual(
                            booking["billing_status"], "calculated"
                        )
                        self.assertEqual(booking["no_show_fee"], fee)

                    else:
                        self.assertEqual(
                            booking["billing_status"], "pending"
                        )
                        self.assertNotIn("no_show_fee", booking)