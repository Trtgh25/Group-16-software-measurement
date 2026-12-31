"""Manual symbolic execution of BK1. Each path assumes earlier checks passed."""
from datetime import datetime
from unittest.mock import patch

from weaj1.test.booking_checks import BookingChecks


class TestBK1Symbolic(BookingChecks):

    def test_member_paths(self):
        # P1 missing, P2 present but unknown, P3 known but ineligible
        self.reject("Member ID is required", member_id="")
        self.reject("Member not found", member_id="M999")
        self.reject("Member is not eligible to book", member_id="M002")

    def test_vehicle_paths(self):
        # P4 missing, P5 present but unknown, P6 known but unavailable
        self.reject("Vehicle ID is required", vehicle_id="")
        self.reject("Vehicle not found", vehicle_id="V999")
        self.reject("Vehicle is unavailable", vehicle_id="V002")

    def test_date_paths(self):
        # P7 missing start, P8 start present but end missing
        missing = "Booking dates and times are required"
        self.reject(missing, start_time="")
        self.reject(missing, end_time="")

        # P9 start fails parsing, P10 only end fails parsing
        invalid = "Invalid date or time format"
        self.reject(invalid, start_time="bad")
        self.reject(invalid, end_time="bad")

    def test_time_paths(self):
        # S = start, E = end, N = current time
        with patch("bookings.booking.datetime", wraps=datetime) as clock:
            clock.now.return_value = self.start

            # P11: S < N
            self.reject("Booking cannot start in the past", start_time=self.at(-5))

            # P12: S >= N and E <= S
            self.reject("End time must be after start time", end_time=self.at(0))

            # P13: S >= N and E > S
            self.confirm()