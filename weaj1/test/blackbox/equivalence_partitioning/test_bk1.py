"""BK1 Equivalence. Lecture 7. Representative member, vehicle and time classes with other fields valid."""
from weaj1.test.booking_checks import BookingChecks


class TestEquivalence(BookingChecks):
    def test_unknown_member(self):
        self.reject("Member not found", member_id="M999")

    def test_ineligible_member(self):
        self.reject("Member is not eligible to book", member_id="M002")

    def test_unknown_vehicle(self):
        self.reject("Vehicle not found", vehicle_id="V999")

    def test_unavailable_vehicle(self):
        self.reject("Vehicle is unavailable", vehicle_id="V002")

    def test_invalid_start(self):
        self.reject("Invalid date or time format", start_time="bad")

    def test_past_start(self):
        self.reject("Booking cannot start in the past", start_time=self.at(-4320))

    def test_before_start(self):
        self.reject("End time must be after start time", end_time=self.at(-1))

    def test_valid_booking(self):
        self.confirm()

    def test_non_string_start(self):
        self.reject("Invalid date or time format", start_time=123)
