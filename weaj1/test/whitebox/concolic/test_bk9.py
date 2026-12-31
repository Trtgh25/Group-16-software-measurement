"""BK9 concolic testing for vehicle returns."""

from copy import deepcopy
from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK9Concolic(TestCase):

    def setUp(self):
        self.manager = BookingManager()

        self.booking = {
            "vehicle_id": "V001",
            "status": "active",
            "start_mileage": 15000,
            "collected_at": "2027-01-10 10:00",
            "end_time": "2027-01-10 12:00"
        }

        self.manager.bookings["B1"] = self.booking
        self.vehicle = self.manager.vehicles["V001"]
        self.due = datetime(2027, 1, 10, 12)

        self.clock = self.enterContext(
            patch("bookings.booking.datetime", wraps=datetime)
        )
        self.clock.now.return_value = self.due

        self.pricing = Mock()
        self.pricing.calcMileageCharge.return_value = {
            "mileageCharge": 2
        }
        self.pricing.calcLateFee.return_value = {"feeAmt": 0}

        self.enterContext(
            patch.dict("sys.modules", {"pricing": self.pricing})
        )

    def submit(self, mileage=15030):
        return self.manager.process_return("B1", "V001", mileage)

    def test_seed(self):
        # C01: return exactly at the scheduled time
        self.assertEqual(self.submit(), "B1")
        self.assertFalse(self.booking["late_return"])
        self.assertEqual(self.booking["miles_driven"], 30)
        self.assertEqual(self.booking["billing_status"], "calculated")
        self.assertEqual(self.vehicle["mileage"], 15030)

    def test_one_second_late(self):
        # C02: return one second after the scheduled time
        now = self.due + timedelta(seconds=1)
        self.clock.now.return_value = now

        self.assertEqual(self.submit(), "B1")
        self.assertTrue(self.booking["late_return"])
        self.assertEqual(self.booking["late_fee"], 0)

        self.assertEqual(
            datetime.fromisoformat(self.booking["returned_at"]), now
        )

        self.pricing.calcLateFee.assert_called_once_with(
            "economy", self.due, now
        )

    def test_mileage_limits(self):
        # C03: return mileage equals starting mileage
        self.pricing.calcMileageCharge.return_value = {
            "mileageCharge": 0
        }

        self.assertEqual(self.submit(15000), "B1")
        self.assertEqual(self.booking["miles_driven"], 0)
        self.assertEqual(self.vehicle["mileage"], 15000)

    def test_decreasing_mileage(self):
        # C04: below starting mileage
        # C05: below current vehicle mileage only
        cases = [
            ("C04", 15000, 14999),
            ("C05", 15001, 15000)
        ]

        for case, current, reading in cases:
            with self.subTest(case=case):
                self.vehicle["mileage"] = current

                before = deepcopy(
                    (self.manager.bookings, self.manager.vehicles)
                )

                self.assertEqual(
                    self.submit(reading), "Mileage cannot decrease"
                )

                self.assertEqual(
                    (self.manager.bookings, self.manager.vehicles),
                    before
                )

                self.assertEqual(self.pricing.mock_calls, [])

    def test_fee_failure(self):
        # C06: mileage succeeds but late fee calculation fails
        self.pricing.calcLateFee.side_effect = ValueError(
            "Invalid fee"
        )

        self.assertEqual(self.submit(), "B1")

        self.pricing.calcMileageCharge.assert_called_once_with(
            "economy", 15000, 15030
        )

        self.assertEqual(self.booking["status"], "completed")
        self.assertEqual(self.vehicle["mileage"], 15030)
        self.assertEqual(self.booking["billing_status"], "pending")
        self.assertEqual(self.booking["billing_error"], "Invalid fee")