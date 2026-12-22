from unittest import TestCase
from bookings.booking import BookingManager


class TestBK4Boundary(TestCase):

    def setUp(self):
        self.manager = BookingManager()

        self.filters = {
            "start_date": "2027-01-10",
            "end_date": "2027-01-20"
        }

    def check_date(self, date):

        # Create a sample booking
        self.manager.bookings["B001"] = {
            "booking_id": "B001",
            "member_id": "M001",
            "vehicle_id": "V001",
            "start_time": date + " 10:00",
            "end_time": date + " 12:00",
            "status": "confirmed"
        }

        return self.manager.view_booking_history(
            "M001", self.filters
        )

    # Start date boundary
    def test_before_start_date(self):
        result = self.check_date("2027-01-09")
        self.assertEqual(result, "No bookings found")

    def test_on_start_date(self):
        result = self.check_date("2027-01-10")
        self.assertEqual(result[0]["booking_id"], "B001")

    def test_after_start_date(self):
        result = self.check_date("2027-01-11")
        self.assertEqual(result[0]["booking_id"], "B001")

    # End date boundary
    def test_before_end_date(self):
        result = self.check_date("2027-01-19")
        self.assertEqual(result[0]["booking_id"], "B001")

    def test_on_end_date(self):
        result = self.check_date("2027-01-20")
        self.assertEqual(result[0]["booking_id"], "B001")

    def test_after_end_date(self):
        result = self.check_date("2027-01-21")
        self.assertEqual(result, "No bookings found")