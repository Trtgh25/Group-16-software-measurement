"""BK4 manual symbolic tests for booking history."""
from unittest import TestCase
from bookings.booking import BookingManager


class TestBK4Symbolic(TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.view = self.manager.view_booking_history
        self.record = {
            "booking_id": "B1",
            "member_id": "M001",
            "vehicle_id": "V001",
            "status": "confirmed",
            "start_time": "2027-01-10 10:00"
        }
        self.manager.bookings["B1"] = self.record

    def test_validation_paths(self):
        # Each input fails after earlier checks pass
        cases = [
            ("P1", "", None, "Member ID is required"),
            ("P2", 123, None, "Member not found"),
            ("P3", "M999", None, "Member not found"),
            ("P4", "M001", [], "Invalid filters"),
            ("P5", "M001", {"price": 5}, "Invalid filters"),
            ("P6", "M001", {"start_date": "bad"}, "Invalid date format"),
            ("P7", "M001", {"end_date": "2027-1-10"}, "Invalid date format"),
            ("P8", "M001", {"start_date": "2027-01-11",
                            "end_date": "2027-01-10"}, "Invalid date range"),
            ("P9", "M001", {"status": "unknown"}, "Invalid booking status"),
            ("P10", "M001", {"vehicle_id": 123}, "Invalid vehicle ID"),
            ("P11", "M001", {"vehicle_id": "V999"}, "Invalid vehicle ID"),
        ]

        for path, member, filters, expected in cases:
            with self.subTest(path=path):
                self.assertEqual(self.view(member, filters), expected)

    def test_exclusion_paths(self):
        # D represents the booking date
        cases = [
            ("P12", "M002", {}),
            ("P13", "M001", {"start_date": "2027-01-11"}),
            ("P14", "M001", {"end_date": "2027-01-09"}),
            ("P15", "M001", {"status": "cancelled"}),
            ("P16", "M001", {"vehicle_id": "V002"}),
        ]

        for path, member, filters in cases:
            with self.subTest(path=path):
                self.assertEqual(
                    self.view(member, filters), "No bookings found"
                )

    def test_matching_filters(self):
        # P17: start = D = end, status and vehicle match
        filters = {
            "start_date": "2027-01-10",
            "end_date": "2027-01-10",
            "status": "confirmed",
            "vehicle_id": "V001"
        }
        self.assertEqual(self.view("M001", filters), [self.record])

    def test_unfiltered_history(self):
        # P18: Two owned bookings and one belonging to another member
        earlier = {
            **self.record,
            "booking_id": "B2",
            "start_time": "2027-01-09 10:00"
        }
        self.manager.bookings["B2"] = earlier
        self.manager.bookings["B3"] = {
            **self.record,
            "booking_id": "B3",
            "member_id": "M002"
        }

        result = self.view("M001")

        self.assertEqual(result, [earlier, self.record])
        self.assertIsNot(result[0], earlier)