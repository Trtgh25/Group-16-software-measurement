import sys
import unittest
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK9Category(unittest.TestCase):

    def setUp(self):
        timer = patch("bookings.booking.datetime", wraps=datetime)
        self.clock = timer.start()
        self.addCleanup(timer.stop)

    def prepare(self, offset=0):
        self.manager = BookingManager()
        self.clock.now.return_value = datetime(2027, 1, 9, 10)
        self.key = self.manager.create_booking(
            "M001", "V001", "2027-01-10 10:00", "2027-01-10 12:00"
        )

        self.clock.now.return_value = datetime(2027, 1, 10, 10)
        self.assertEqual(self.manager.process_collection(self.key, "M001"), self.key)
        self.clock.now.return_value = datetime(2027, 1, 10, 12) + timedelta(minutes=offset)
        self.booking = self.manager.bookings[self.key]

    # Test cases 1 to 14
    def test_rejected_returns(self):
        inactive = "Only active bookings can be returned"
        invalid = "Invalid return mileage"

        cases = [
            (1, {"key": None}, "Booking not found"),
            (2, {"key": "unknown"}, "Booking not found"),
            (3, {"vehicle": None}, "Vehicle not found"),
            (4, {"vehicle": "V999"}, "Vehicle not found"),
            (5, {"vehicle": "V003"}, "Vehicle does not match booking"),
            (6, {"status": "confirmed"}, inactive),
            (7, {"status": "cancelled"}, inactive),
            (8, {"status": "completed"}, inactive),
            (9, {"status": "no_show"}, inactive),
            (10, {"miles": None}, invalid),
            (11, {"miles": -1}, invalid),
            (12, {"miles": "15030"}, invalid),
            (13, {"miles": 14999}, "Mileage cannot decrease"),
            (14, {"offset": -121}, "Return cannot be before collection"),
        ]

        for frame, data, expected in cases:
            with self.subTest(frame=frame):
                self.prepare(data.get("offset", 0))
                self.booking["status"] = data.get("status", "active")
                before = self.booking.copy()

                result = self.manager.process_return(
                    data.get("key", self.key),
                    data.get("vehicle", "V001"),
                    data.get("miles", 15030)
                )

                self.assertEqual(result, expected)
                self.assertEqual(self.manager.bookings[self.key], before)
                self.assertEqual(self.manager.vehicles["V001"]["mileage"], 15000)

    def check_completed(self):
        result = self.manager.process_return(self.key, "V001", 15030)
        self.assertEqual(result, self.key)
        self.assertEqual(self.booking["status"], "completed")
        self.assertEqual(self.booking["miles_driven"], 30)
        self.assertEqual(self.manager.vehicles["V001"]["mileage"], 15030)

    # Test case 15
    def test_frame_15_failed_calculation(self):
        self.prepare()
        pricing = Mock()
        pricing.calcMileageCharge.side_effect = ValueError("Calculation failed")

        with patch.dict(sys.modules, {"pricing": pricing}):
            self.check_completed()

        self.assertEqual(self.booking["billing_status"], "pending")
        self.assertEqual(self.booking["billing_error"], "Calculation failed")

    # Test cases 16 to 23
    def test_frames_16_to_23(self):
        for frame, offset in [(16, -30), (18, 0), (20, 15), (22, 16)]:
            for available in (True, False):
                with self.subTest(frame=frame if available else frame + 1):
                    self.prepare(offset)
                    pricing = Mock() if available else None

                    if available:
                        fee = Decimal("6.00" if frame == 22 else "0.00")
                        pricing.calcMileageCharge.return_value = {
                            "mileageCharge": Decimal("2.00")
                        }
                        pricing.calcLateFee.return_value = {"feeAmt": fee}

                    with patch.dict(sys.modules, {"pricing": pricing}):
                        self.check_completed()

                    self.assertEqual(self.booking["late_return"], offset > 0)

                    if available:
                        self.assertEqual(self.booking["billing_status"], "calculated")
                        self.assertEqual(self.booking["mileage_charge"], Decimal("2.00"))
                        self.assertEqual(self.booking["late_fee"], fee)
                    else:
                        self.assertEqual(self.booking["billing_status"], "pending")
                        self.assertTrue(self.booking["billing_error"])