from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import Mock, patch
from decimal import Decimal
from bookings.booking import BookingManager


class TestBK5Boundary(TestCase):

    def setUp(self):
        self.manager = BookingManager()

        self.start = (datetime.now() + timedelta(days=2)).replace(
            second=0, microsecond=0
        )

        self.booking_id = self.manager.create_booking(
            "M001", "V001", self.at(0), self.at(120)
        )

        # Isolate booking validation from pricing
        pricing = Mock()
        pricing.calcTimeCharge.return_value = {
            "timeCharge": Decimal("10.00")
        }

        self.pricing_patch = patch.dict(
            "sys.modules", {"pricing": pricing}
        )
        self.pricing_patch.start()
        self.addCleanup(self.pricing_patch.stop)

    def at(self, minutes):
        return (self.start + timedelta(minutes=minutes)).strftime(
            "%Y-%m-%d %H:%M"
        )

    def modify_end(self, minutes):
        return self.manager.modify_booking(
            self.booking_id, "M001",
            {"end_time": self.at(minutes)}
        )

    # Minimum duration
    def test_below_30_minutes(self):
        result = self.modify_end(29)
        self.assertEqual(result, "Booking must last at least 30 minutes")

    def test_exactly_30_minutes(self):
        result = self.modify_end(30)
        self.assertEqual(result, self.booking_id)

    def test_above_30_minutes(self):
        result = self.modify_end(31)
        self.assertEqual(result, self.booking_id)

    # Maximum duration
    def test_below_7_days(self):
        result = self.modify_end(10079)
        self.assertEqual(result, self.booking_id)

    def test_exactly_7_days(self):
        result = self.modify_end(10080)
        self.assertEqual(result, self.booking_id)

    def test_above_7_days(self):
        result = self.modify_end(10081)
        self.assertEqual(result, "Booking cannot exceed 7 days")

    # Booking clash boundaries
    def test_before_next_booking(self):
        self.manager.create_booking(
            "M001", "V001", self.at(180), self.at(300)
        )
        result = self.modify_end(179)
        self.assertEqual(result, self.booking_id)

    def test_at_next_booking(self):
        self.manager.create_booking(
            "M001", "V001", self.at(180), self.at(300)
        )
        result = self.modify_end(180)
        self.assertEqual(result, self.booking_id)

    def test_overlap_next_booking(self):
        self.manager.create_booking(
            "M001", "V001", self.at(180), self.at(300)
        )
        result = self.modify_end(181)
        self.assertEqual(result, "Vehicle is already booked for this period")