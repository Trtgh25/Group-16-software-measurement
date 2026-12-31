"""BK4 cases derived manually from a matching history request."""
from unittest import TestCase
from bookings.booking import BookingManager


class TestBK4Concolic(TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.view = self.manager.view_booking_history

        self.record = {
            "booking_id": "B1",
            "member_id": "M001",
            "start_time": "2027-01-10 10:00",
            "status": "confirmed",
            "vehicle_id": "V001"
        }

        self.manager.bookings["B1"] = self.record

        self.seed = {
            "start_date": "2027-01-09",
            "end_date": "2027-01-11",
            "status": "confirmed",
            "vehicle_id": "V001"
        }

    def test_seed(self):
        # C01: All filters match
        self.assertEqual(self.view("M001", self.seed), [self.record])

    def test_filter_flips(self):
        # Change one condition while keeping the request valid
        cases = [
            ("C02", "vehicle_id", "V002"),
            ("C03", "status", "cancelled"),
            ("C04", "end_date", "2027-01-09"),
            ("C05", "start_date", "2027-01-11"),
        ]

        for case, key, value in cases:
            with self.subTest(case=case):
                filters = {**self.seed, key: value}
                self.assertEqual(
                    self.view("M001", filters), "No bookings found"
                )

    def test_owner_flip(self):
        # C06: All filters match but the member is different
        self.assertEqual(
            self.view("M002", self.seed), "No bookings found"
        )

    def test_validation_flips(self):
        # Reverse an earlier validation condition in each case
        cases = [
            ("C07", "vehicle_id", "V999", "Invalid vehicle ID"),
            ("C08", "status", "unknown", "Invalid booking status"),
            ("C09", "start_date", "2027-01-12", "Invalid date range"),
            ("C10", "end_date", "bad", "Invalid date format"),
            ("C11", "price", 5, "Invalid filters"),
        ]

        for case, key, value, expected in cases:
            with self.subTest(case=case):
                filters = {**self.seed, key: value}
                self.assertEqual(self.view("M001", filters), expected)