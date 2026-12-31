from datetime import datetime
from unittest.mock import patch

from weaj1.test.booking_checks import BookingChecks


class TestBK1Concolic(BookingChecks):

    def test_seed_and_time_flips(self):
        with patch("bookings.booking.datetime", wraps=datetime) as clock:
            clock.now.return_value = self.start

            # C01: M001, V001, start = now, end = now + 60 minutes
            self.confirm()

            # C02: negate end > start by making them equal
            self.reject("End time must be after start time",
                        end_time=self.at(0))

            # C03: negate start >= now, keeping end > start
            self.reject("Booking cannot start in the past",
                        start_time=self.at(-1))

    def test_date_flips(self):
        invalid = "Invalid date or time format"
        missing = "Booking dates and times are required"

        # C04 and C05: keep both dates present, fail one parse
        self.reject(invalid, end_time="bad")
        self.reject(invalid, start_time="bad")

        # C06 and C07: remove one date from the seed
        self.reject(missing, end_time="")
        self.reject(missing, start_time="")

    def test_vehicle_flips(self):
        # C08 to C10: negate availability, existence, then presence
        self.reject("Vehicle is unavailable", vehicle_id="V002")
        self.reject("Vehicle not found", vehicle_id="V999")
        self.reject("Vehicle ID is required", vehicle_id="")

    def test_member_flips(self):
        # C11 to C13: negate eligibility, existence, then presence
        self.reject("Member is not eligible to book", member_id="M002")
        self.reject("Member not found", member_id="M999")
        self.reject("Member ID is required", member_id="")