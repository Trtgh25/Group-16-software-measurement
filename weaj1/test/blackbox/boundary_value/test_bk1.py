"""BK1 Boundary. Lecture 7. End time one minute below, at and one minute above the start."""
from weaj1.test.booking_checks import BookingChecks


class TestBoundary(BookingChecks):
    def test_before_start(self):
        self.reject("End time must be after start time", end_time=self.at(-1))

    def test_equal_times(self):
        self.reject("End time must be after start time", end_time=self.at(0))

    def test_one_minute(self):
        self.reject(
            "Booking must last at least 30 minutes",
            end_time=self.at(1)
        )
