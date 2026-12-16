from unittest import TestCase
from bookings.booking import BookingManager


class TestBK3Conditions(TestCase):

    def setUp(self):
        self.manager = BookingManager()

        # Existing booking from 10am to 12pm
        self.manager.bookings["B001"] = {
            "vehicle_id": "V001",
            "start_time": "2027-01-05 10:00",
            "end_time": "2027-01-05 12:00",
            "status": "confirmed"
        }

    def check_clash(self, start, end):
        return self.manager.check_booking_clash(
            "V001", start, end
        )

    def test_no_existing_bookings(self):
        self.manager.bookings.clear()

        self.assertFalse(self.check_clash(
            "2027-01-05 10:00", "2027-01-05 11:00"
        ))

    def test_different_vehicle(self):
        self.manager.bookings["B001"]["vehicle_id"] = "V003"

        self.assertFalse(self.check_clash(
            "2027-01-05 10:00", "2027-01-05 11:00"
        ))

    def test_cancelled_status(self):
        self.manager.bookings["B001"]["status"] = "cancelled"

        self.assertFalse(self.check_clash(
            "2027-01-05 10:00", "2027-01-05 11:00"
        ))

    def test_completed_status(self):
        self.manager.bookings["B001"]["status"] = "completed"

        self.assertFalse(self.check_clash(
            "2027-01-05 10:00", "2027-01-05 11:00"
        ))

    # Both overlap conditions are true
    def test_both_conditions_true(self):
        self.assertTrue(self.check_clash(
            "2027-01-05 11:00", "2027-01-05 13:00"
        ))

    # First overlap condition is false
    def test_start_after_existing_end(self):
        self.assertFalse(self.check_clash(
            "2027-01-05 13:00", "2027-01-05 15:00"
        ))

    # Second overlap condition is false
    def test_end_before_existing_start(self):
        self.assertFalse(self.check_clash(
            "2027-01-05 08:00", "2027-01-05 09:00"
        ))

    def test_multiple_bookings(self):
        self.manager.bookings["B002"] = {
            "vehicle_id": "V001",
            "start_time": "2027-01-05 14:00",
            "end_time": "2027-01-05 16:00",
            "status": "confirmed"
        }

        self.assertTrue(self.check_clash(
            "2027-01-05 15:00", "2027-01-05 17:00"
        ))