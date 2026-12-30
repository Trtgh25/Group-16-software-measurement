import sys
import unittest
from datetime import datetime
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK9Conditions(unittest.TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.vehicle = self.manager.vehicles["V001"]
        self.vehicle["mileage"] = 15000
        self.booking = {
            "booking_id": "B1", "vehicle_id": "V001", "member_id": "M001",
            "status": "active", "start_mileage": 15000,
            "collected_at": "2027-01-10 10:00",
            "end_time": "2027-01-10 12:00"
        }
        self.manager.bookings["B1"] = self.booking

        timer = patch("bookings.booking.datetime", wraps=datetime)
        self.clock = timer.start()
        self.addCleanup(timer.stop)
        self.clock.now.return_value = datetime(2027, 1, 10, 12)
        self.process = self.manager.process_return

    def test_id_conditions(self):
        for key in (None, "B999"):
            with self.subTest(key=key):
                self.assertEqual(self.process(key, "V001", 15030),
                                 "Booking not found")

        for vehicle in (None, "V999"):
            with self.subTest(vehicle=vehicle):
                self.assertEqual(self.process("B1", vehicle, 15030),
                                 "Vehicle not found")

    def test_vehicle_and_status(self):
        self.assertEqual(self.process("B1", "V003", 15030),
                         "Vehicle does not match booking")

        self.booking["status"] = "completed"
        self.assertEqual(self.process("B1", "V001", 15030),
                         "Only active bookings can be returned")

    def test_mileage_type_and_sign(self):
        for reading in (True, -1):
            with self.subTest(reading=reading):
                self.assertEqual(self.process("B1", "V001", reading),
                                 "Invalid return mileage")

    def test_mileage_decrease(self):
        for start, current in [(15020, 15000), (15000, 15020)]:
            with self.subTest(start=start, current=current):
                self.booking["start_mileage"] = start
                self.vehicle["mileage"] = current

                self.assertEqual(self.process("B1", "V001", 15010),
                                 "Mileage cannot decrease")
                self.assertEqual(self.vehicle["mileage"], current)
                self.assertEqual(self.booking["status"], "active")

    def test_before_collection(self):
        self.clock.now.return_value = datetime(2027, 1, 10, 9, 59)
        self.assertEqual(self.process("B1", "V001", 15030),
                         "Return cannot be before collection")

    def test_on_time(self):
        pricing = Mock()
        pricing.calcMileageCharge.return_value = {"mileageCharge": 2}
        pricing.calcLateFee.return_value = {"feeAmt": 0}

        with patch.dict(sys.modules, {"pricing": pricing}):
            self.assertEqual(self.process("B1", "V001", 15030), "B1")

        self.assertFalse(self.booking["late_return"])
        self.assertEqual(self.booking["billing_status"], "calculated")

    def test_missing_pricing(self):
        with patch.dict(sys.modules, {"pricing": None}):
            self.assertEqual(self.process("B1", "V001", 15030), "B1")

        self.assertEqual(self.booking["billing_status"], "pending")
        self.assertEqual(self.booking["status"], "completed")

    def test_late_fee_failure(self):
        self.clock.now.return_value = datetime(2027, 1, 10, 12, 16)
        pricing = Mock()
        pricing.calcMileageCharge.return_value = {"mileageCharge": 2}
        pricing.calcLateFee.side_effect = ValueError("Late fee failed")

        with patch.dict(sys.modules, {"pricing": pricing}):
            self.assertEqual(self.process("B1", "V001", 15030), "B1")

        self.assertTrue(self.booking["late_return"])
        self.assertEqual(self.booking["billing_status"], "pending")
        self.assertEqual(self.booking["billing_error"], "Late fee failed")
        self.assertEqual(self.vehicle["mileage"], 15030)