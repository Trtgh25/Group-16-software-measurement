"""BK9 symbolic paths for vehicle returns."""

from copy import deepcopy
from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK9Symbolic(TestCase):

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

        self.notify = self.enterContext(
            patch.object(self.manager, "notify_waiting_members")
        )

        self.pricing = Mock()
        self.pricing.calcMileageCharge.return_value = {
            "mileageCharge": 2
        }
        self.pricing.calcLateFee.return_value = {"feeAmt": 0}

        self.enterContext(
            patch.dict("sys.modules", {"pricing": self.pricing})
        )

    def reject(self, error, bid="B1", vehicle="V001", mileage=15030):
        before = deepcopy(
            (self.manager.bookings, self.manager.vehicles)
        )

        result = self.manager.process_return(bid, vehicle, mileage)

        self.assertEqual(result, error)
        self.assertEqual(
            (self.manager.bookings, self.manager.vehicles), before
        )
        self.notify.assert_not_called()

    def test_booking_and_vehicle(self):
        # P1 to P5: booking and vehicle validation
        self.reject("Booking not found", bid=None)
        self.reject("Booking not found", bid="B9")
        self.reject("Vehicle not found", vehicle=None)
        self.reject("Vehicle not found", vehicle="V999")
        self.reject("Vehicle does not match booking", vehicle="V003")

        # P6: booking is not active
        self.booking["status"] = "completed"
        self.reject("Only active bookings can be returned")

    def test_mileage(self):
        # P7 and P8: invalid type and negative mileage
        self.reject("Invalid return mileage", mileage=True)
        self.reject("Invalid return mileage", mileage=-1)

        # P9: below starting mileage
        self.reject("Mileage cannot decrease", mileage=14999)

        # P10: below current vehicle mileage
        self.vehicle["mileage"] = 15031
        self.reject("Mileage cannot decrease", mileage=15030)

    def test_before_collection(self):
        # P11: return before collection
        self.clock.now.return_value = datetime(2027, 1, 10, 9, 59)
        self.reject("Return cannot be before collection")

    def complete(self, billing):
        result = self.manager.process_return("B1", "V001", 15030)

        self.assertEqual(result, "B1")
        self.assertEqual(self.booking["status"], "completed")
        self.assertEqual(self.booking["billing_status"], billing)
        self.assertEqual(self.booking["miles_driven"], 30)
        self.assertEqual(self.vehicle["mileage"], 15030)
        self.notify.assert_called_once_with()

    def test_on_time(self):
        # P12: successful return at the scheduled time
        self.complete("calculated")

        self.assertFalse(self.booking["late_return"])
        self.assertEqual(self.booking["late_fee"], 0)
        self.assertEqual(self.booking["mileage_charge"], 2)

        self.pricing.calcMileageCharge.assert_called_once_with(
            "economy", 15000, 15030
        )

    def test_late(self):
        # P13: late return with a calculated charge
        now = self.due + timedelta(minutes=16, seconds=30)
        self.clock.now.return_value = now

        self.pricing.calcLateFee.return_value = {"feeAmt": 6}

        self.complete("calculated")

        self.assertTrue(self.booking["late_return"])
        self.assertEqual(self.booking["late_fee"], 6)

        self.assertEqual(
            datetime.fromisoformat(self.booking["returned_at"]), now
        )

        self.pricing.calcLateFee.assert_called_once_with(
            "economy", self.due, now
        )

    def test_missing_pricing(self):
        # P14: pricing module unavailable
        with patch.dict("sys.modules", {"pricing": None}):
            self.complete("pending")

        self.assertTrue(self.booking["billing_error"])

    def test_mileage_error(self):
        # P15: mileage calculation fails
        self.pricing.calcMileageCharge.side_effect = ValueError(
            "Invalid mileage"
        )

        self.complete("pending")

        self.assertEqual(
            self.booking["billing_error"], "Invalid mileage"
        )
        self.pricing.calcLateFee.assert_not_called()

    def test_late_fee_error(self):
        # P16: late fee calculation fails
        self.clock.now.return_value = self.due + timedelta(minutes=16)

        self.pricing.calcLateFee.side_effect = ValueError(
            "Invalid fee"
        )

        self.complete("pending")

        self.assertEqual(self.booking["billing_error"], "Invalid fee")
        self.assertNotIn("late_fee", self.booking)