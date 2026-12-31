"""BK8 symbolic testing for vehicle collection and no shows."""

from copy import deepcopy
from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK8Symbolic(TestCase):

    def setUp(self):
        self.manager = BookingManager()

        self.booking = {
            "member_id": "M001",
            "vehicle_id": "V001",
            "status": "confirmed",
            "price": 8,
            "start_time": "2027-01-10 10:00",
            "end_time": "2027-01-10 12:00"
        }

        self.manager.bookings["B1"] = self.booking
        self.start = datetime(2027, 1, 10, 10)

        self.clock = self.enterContext(
            patch("bookings.booking.datetime", wraps=datetime)
        )
        self.clock.now.return_value = self.start

        self.pricing = Mock()
        self.pricing.calcTimeCharge.return_value = {"timeCharge": 8}
        self.pricing.calcCancelFee.return_value = {"feeAmt": 8}

        self.enterContext(
            patch.dict("sys.modules", {"pricing": self.pricing})
        )

    def reject(self, error, bid="B1", member="M001"):
        before = deepcopy(self.manager.bookings)

        result = self.manager.process_collection(bid, member)

        self.assertEqual(result, error)
        self.assertEqual(self.manager.bookings, before)

    def test_access(self):
        # P1 to P5: booking and member validation
        self.reject("Booking not found", bid=None)
        self.reject("Booking not found", bid="B9")
        self.reject("Member not found", member=None)
        self.reject("Member not found", member="M999")
        self.reject("Member does not match booking", member="M002")

    def test_status_and_time(self):
        # P6: cancelled booking
        with patch.dict(self.booking, status="cancelled"):
            self.reject("Only confirmed bookings can be collected")

        # P7: early collection
        self.clock.now.return_value = self.start - timedelta(seconds=1)
        self.reject("Too early to collect vehicle")

    def test_vehicle_and_mileage(self):
        # P8 and P9: missing or unavailable vehicle
        for path, vehicle in [("P8", "V999"), ("P9", "V002")]:
            with self.subTest(path=path):
                with patch.dict(self.booking, vehicle_id=vehicle):
                    self.reject("Vehicle is unavailable")

        # P10 and P11: invalid mileage type or negative mileage
        for path, value in [("P10", True), ("P11", -1)]:
            with self.subTest(path=path):
                self.manager.vehicles["V001"]["mileage"] = value
                self.reject("Invalid starting mileage")

    def test_collection_at_limit(self):
        # P12: collection exactly 30 minutes after start
        self.clock.now.return_value = self.start + timedelta(minutes=30)

        self.assertEqual(
            self.manager.process_collection("B1", "M001"), "B1"
        )

        self.assertEqual(self.booking["status"], "active")
        self.assertEqual(self.booking["start_mileage"], 15000)
        self.assertEqual(
            self.booking["collected_at"], "2027-01-10 10:30"
        )
        self.pricing.calcCancelFee.assert_not_called()

    def missed(self, minutes=31):
        now = self.start + timedelta(minutes=minutes)
        self.clock.now.return_value = now

        with patch.object(
            self.manager, "notify_waiting_members"
        ) as notify:
            result = self.manager.process_collection("B1", "M001")
            notify.assert_called_once_with()

        self.assertEqual(result, "No show recorded")
        self.assertEqual(self.booking["status"], "no_show")
        self.assertEqual(
            self.booking["no_show_at"],
            now.strftime("%Y-%m-%d %H:%M")
        )

    def test_late_with_stored_price(self):
        # P13: more than 30 minutes late
        self.missed()

        self.pricing.calcTimeCharge.assert_not_called()

        self.pricing.calcCancelFee.assert_called_once_with(
            8, self.start, self.clock.now.return_value, noShow=True
        )

        self.assertEqual(self.booking["billing_status"], "calculated")
        self.assertEqual(self.booking["no_show_fee"], 8)

    def test_at_end_without_price(self):
        # P14: booking ends exactly 30 minutes after start
        self.booking["end_time"] = "2027-01-10 10:30"
        self.booking.pop("price")

        self.missed(30)

        self.pricing.calcTimeCharge.assert_called_once_with(
            "economy", self.start, self.start + timedelta(minutes=30)
        )

        self.assertEqual(self.booking["price"], 8)
        self.assertEqual(self.booking["billing_status"], "calculated")

    def test_missing_pricing(self):
        # P15: pricing module unavailable
        with patch.dict("sys.modules", {"pricing": None}):
            self.missed()

        self.assertEqual(self.booking["billing_status"], "pending")
        self.assertTrue(self.booking["billing_error"])

    def test_missing_vehicle_and_price(self):
        # P16: missing vehicle and original price
        self.booking.pop("price")
        self.booking["vehicle_id"] = "V999"

        self.pricing.calcTimeCharge.side_effect = ValueError(
            "Unknown category"
        )

        self.missed()

        self.pricing.calcTimeCharge.assert_called_once_with(
            None, self.start, datetime(2027, 1, 10, 12)
        )

        self.pricing.calcCancelFee.assert_not_called()

        self.assertEqual(self.booking["billing_status"], "pending")
        self.assertEqual(
            self.booking["billing_error"], "Unknown category"
        )