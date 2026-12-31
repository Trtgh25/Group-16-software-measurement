import unittest
from copy import deepcopy
from datetime import datetime
from unittest.mock import patch

from bookings.booking import BookingManager


class TestBK8Equivalence(unittest.TestCase):

    def setUp(self):
        self.m = BookingManager()

        clock = patch("bookings.booking.datetime", wraps=datetime)
        self.clock = clock.start()
        self.addCleanup(clock.stop)

        self.clock.now.return_value = datetime(2027, 1, 9, 10)

        self.key = self.m.create_booking(
            "M001", "V001", "2027-01-10 10:00", "2027-01-10 12:00"
        )

        self.assertIn(self.key, self.m.bookings)

        self.clock.now.return_value = datetime(2027, 1, 10, 10, 15)

    # Check rejected collections remain unchanged
    def reject(self, key, member, expected):
        before = deepcopy(self.m.bookings)

        self.assertEqual(
            self.m.process_collection(key, member), expected
        )

        self.assertEqual(self.m.bookings, before)

    # Invalid booking and member details
    def test_invalid_details(self):
        cases = [
            (None, "M001", "Booking not found"),
            ("B999", "M001", "Booking not found"),
            (self.key, None, "Member not found"),
            (self.key, "M999", "Member not found"),
            (self.key, "M002", "Member does not match booking")
        ]

        for key, member, error in cases:
            with self.subTest(key=key, member=member):
                self.reject(key, member, error)

    # Invalid booking statuses
    def test_invalid_status(self):
        for status in ("active", "cancelled", "completed", "no_show"):
            with self.subTest(status=status):
                self.m.bookings[self.key]["status"] = status

                self.reject(
                    self.key, "M001",
                    "Only confirmed bookings can be collected"
                )

    # Unavailable vehicle
    def test_unavailable_vehicle(self):
        self.m.vehicles["V001"]["available"] = False

        self.reject(self.key, "M001", "Vehicle is unavailable")

    # Invalid mileage values
    def test_invalid_mileage(self):
        for value in (None, "15000", True, 12.5):
            with self.subTest(mileage=value):
                self.m.vehicles["V001"]["mileage"] = value

                self.reject(
                    self.key, "M001", "Invalid starting mileage"
                )

    # Successful collection
    def test_valid_collection(self):
        result = self.m.process_collection(self.key, "M001")

        booking = self.m.bookings[self.key]

        self.assertEqual(result, self.key)
        self.assertEqual(booking["status"], "active")
        self.assertEqual(booking["collected_at"], "2027-01-10 10:15")
        self.assertEqual(booking["start_mileage"], 15000)

    # Missed collection with unavailable pricing
    def test_no_show_without_pricing(self):
        self.clock.now.return_value = datetime(2027, 1, 10, 11)

        with patch.dict("sys.modules", {"pricing": None}):
            result = self.m.process_collection(self.key, "M001")

        booking = self.m.bookings[self.key]

        self.assertEqual(result, "No show recorded")
        self.assertEqual(booking["status"], "no_show")
        self.assertEqual(booking["billing_status"], "pending")

        self.assertFalse(self.m.check_booking_clash(
            "V001", "2027-01-10 11:15", "2027-01-10 11:45"
        ))