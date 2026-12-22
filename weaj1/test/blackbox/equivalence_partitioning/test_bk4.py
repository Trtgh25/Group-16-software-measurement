from unittest import TestCase
from bookings.booking import BookingManager


class TestBK4Equivalence(TestCase):

    def setUp(self):
        self.manager = BookingManager()

        # Sample booking history
        self.manager.bookings = {
            "B001": {
                "booking_id": "B001",
                "member_id": "M001",
                "vehicle_id": "V001",
                "start_time": "2027-01-15 10:00",
                "end_time": "2027-01-15 12:00",
                "status": "confirmed"
            },
            "B002": {
                "booking_id": "B002",
                "member_id": "M001",
                "vehicle_id": "V002",
                "start_time": "2027-01-10 10:00",
                "end_time": "2027-01-10 12:00",
                "status": "cancelled"
            },
            "B003": {
                "booking_id": "B003",
                "member_id": "M002",
                "vehicle_id": "V001",
                "start_time": "2027-01-20 10:00",
                "end_time": "2027-01-20 12:00",
                "status": "completed"
            }
        }

    def test_valid_member(self):
        result = self.manager.view_booking_history("M001")
        self.assertEqual(len(result), 2)

    def test_missing_member(self):
        result = self.manager.view_booking_history("")
        self.assertEqual(result, "Member ID is required")

    def test_unknown_member(self):
        result = self.manager.view_booking_history("M999")
        self.assertEqual(result, "Member not found")

    def test_booking_ownership(self):
        result = self.manager.view_booking_history("M001")
        self.assertEqual(len(result), 2)

        for booking in result:
            self.assertEqual(booking["member_id"], "M001")

    def test_status_filter(self):
        result = self.manager.view_booking_history(
            "M001", {"status": "confirmed"}
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["booking_id"], "B001")

    def test_vehicle_filter(self):
        result = self.manager.view_booking_history(
            "M001", {"vehicle_id": "V002"}
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["booking_id"], "B002")

    def test_invalid_status(self):
        result = self.manager.view_booking_history(
            "M001", {"status": "unknown"}
        )
        self.assertEqual(result, "Invalid booking status")

    def test_invalid_vehicle(self):
        result = self.manager.view_booking_history(
            "M001", {"vehicle_id": "V999"}
        )
        self.assertEqual(result, "Invalid vehicle ID")

    def test_invalid_date_range(self):
        result = self.manager.view_booking_history("M001", {
            "start_date": "2027-01-20",
            "end_date": "2027-01-10"
        })
        self.assertEqual(result, "Invalid date range")

    def test_invalid_date_format(self):
        result = self.manager.view_booking_history(
            "M001", {"start_date": "15/01/2027"}
        )
        self.assertEqual(result, "Invalid date format")

    def test_multiple_filters(self):
        result = self.manager.view_booking_history("M001", {
            "status": "confirmed",
            "vehicle_id": "V001",
            "start_date": "2027-01-14",
            "end_date": "2027-01-16"
        })
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["booking_id"], "B001")

    def test_no_results(self):
        result = self.manager.view_booking_history(
            "M001", {"status": "completed"}
        )
        self.assertEqual(result, "No bookings found")

    def test_chronological_order(self):
        result = self.manager.view_booking_history("M001")
        self.assertEqual(result[0]["booking_id"], "B002")
        self.assertEqual(result[1]["booking_id"], "B001")