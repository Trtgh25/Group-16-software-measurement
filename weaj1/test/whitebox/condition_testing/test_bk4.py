from unittest import TestCase
from bookings.booking import BookingManager


class TestBK4Conditions(TestCase):

    def setUp(self):
        self.manager = BookingManager()

        self.manager.bookings["B001"] = {
            "booking_id": "B001",
            "member_id": "M001",
            "vehicle_id": "V001",
            "start_time": "2027-01-15 10:00",
            "end_time": "2027-01-15 12:00",
            "status": "confirmed"
        }

    def check_history(self, filters):
        return self.manager.view_booking_history("M001", filters)

    # Member validation
    def test_invalid_member_type(self):
        result = self.manager.view_booking_history(123)
        self.assertEqual(result, "Member not found")

    # Filter validation
    def test_none_filters(self):
        result = self.check_history(None)
        self.assertEqual(len(result), 1)

    def test_empty_filters(self):
        result = self.check_history({})
        self.assertEqual(len(result), 1)

    def test_invalid_filter_type(self):
        result = self.check_history("confirmed")
        self.assertEqual(result, "Invalid filters")

    # Date conditions
    def test_start_date_only(self):
        result = self.check_history({
            "start_date": "2027-01-16"
        })
        self.assertEqual(result, "No bookings found")

    def test_end_date_only(self):
        result = self.check_history({
            "end_date": "2027-01-14"
        })
        self.assertEqual(result, "No bookings found")

    def test_equal_dates(self):
        result = self.check_history({
            "start_date": "2027-01-15",
            "end_date": "2027-01-15"
        })
        self.assertEqual(result[0]["booking_id"], "B001")

    def test_incorrect_date_format(self):
        result = self.check_history({
            "start_date": "2027-1-15"
        })
        self.assertEqual(result, "Invalid date format")

    # Vehicle validation
    def test_invalid_vehicle_type(self):
        result = self.check_history({"vehicle_id": 123})
        self.assertEqual(result, "Invalid vehicle ID")

    # Multiple conditions satisfied
    def test_all_filters_valid(self):
        result = self.check_history({
            "start_date": "2027-01-10",
            "end_date": "2027-01-20",
            "status": "confirmed",
            "vehicle_id": "V001"
        })
        self.assertEqual(result[0]["booking_id"], "B001")