from itertools import product
from unittest import TestCase
from bookings.booking import BookingManager


class TestBK4Category(TestCase):

    def setUp(self):
        self.manager = BookingManager()

        # Create sample bookings
        bookings = [
            ("B001", "V001", "confirmed", "2027-01-05"),
            ("B002", "V002", "cancelled", "2027-01-10"),
            ("B003", "V001", "completed", "2027-01-15")
        ]

        for booking_id, vehicle, status, date in bookings:
            self.manager.bookings[booking_id] = {
                "booking_id": booking_id,
                "member_id": "M001",
                "vehicle_id": vehicle,
                "status": status,
                "start_time": date + " 10:00",
                "end_time": date + " 12:00"
            }

    # Error cases
    def test_missing_member(self):
        result = self.manager.view_booking_history("")
        self.assertEqual(result, "Member ID is required")

    def test_unknown_member(self):
        result = self.manager.view_booking_history("M999")
        self.assertEqual(result, "Member not found")

    def test_reversed_dates(self):
        result = self.manager.view_booking_history("M001", {
            "start_date": "2027-01-20",
            "end_date": "2027-01-10"
        })
        self.assertEqual(result, "Invalid date range")

    def test_malformed_date(self):
        result = self.manager.view_booking_history(
            "M001", {"start_date": "invalid"}
        )
        self.assertEqual(result, "Invalid date format")

    def test_invalid_status(self):
        result = self.manager.view_booking_history(
            "M001", {"status": "unknown"}
        )
        self.assertEqual(result, "Invalid booking status")

    def test_unknown_vehicle(self):
        result = self.manager.view_booking_history(
            "M001", {"vehicle_id": "V999"}
        )
        self.assertEqual(result, "Invalid vehicle ID")

    def test_unsupported_filter(self):
        result = self.manager.view_booking_history(
            "M001", {"price": 50}
        )
        self.assertEqual(result, "Invalid filters")

    def test_invalid_filter_type(self):
        result = self.manager.view_booking_history("M001", [])
        self.assertEqual(result, "Invalid filters")

    # Valid filter combinations
    def test_filter_combinations(self):

        dates = [False, True]
        statuses = [None, "confirmed", "cancelled", "completed"]
        vehicles = [None, "V001"]

        combinations = product(dates, statuses, vehicles)

        for case, (date_filter, status, vehicle) in enumerate(combinations, 9):

            with self.subTest(case=case):

                filters = {}
                expected = ["B001", "B002", "B003"]

                if date_filter:
                    filters["start_date"] = "2027-01-08"
                    filters["end_date"] = "2027-01-20"
                    expected.remove("B001")

                if status:
                    filters["status"] = status
                    status_ids = {
                        "confirmed": "B001",
                        "cancelled": "B002",
                        "completed": "B003"
                    }

                    expected = [
                        booking_id for booking_id in expected
                        if booking_id == status_ids[status]
                    ]

                if vehicle:
                    filters["vehicle_id"] = vehicle
                    expected = [
                        booking_id for booking_id in expected
                        if booking_id != "B002"
                    ]

                result = self.manager.view_booking_history(
                    "M001", filters
                )

                if expected:
                    actual = [booking["booking_id"] for booking in result]
                    self.assertEqual(actual, expected)
                else:
                    self.assertEqual(result, "No bookings found")