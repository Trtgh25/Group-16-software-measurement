"""BK1 Conditions. Lecture 8. Vary both operands in the missing date check. A missing start short circuits the end check."""
from weaj1.test.booking_checks import BookingChecks


class TestConditions(BookingChecks):
    def test_missing_start(self):
        self.reject("Booking dates and times are required", start_time="")

    def test_missing_end(self):
        self.reject("Booking dates and times are required", end_time="")

    def test_both_missing(self):
        self.reject("Booking dates and times are required", start_time="", end_time="")

    def test_valid_booking(self):
        self.confirm()
