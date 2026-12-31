"""BK1 CategoryPartition. Lab 7. Numbers correspond to bk1_frames.txt. Each error frame changes one field."""
from weaj1.test.booking_checks import BookingChecks


class TestCategoryPartition(BookingChecks):
    def test_01_missing_member(self):
        self.reject("Member ID is required", member_id="")

    def test_02_unknown_member(self):
        self.reject("Member not found", member_id="M999")

    def test_03_ineligible_member(self):
        self.reject("Member is not eligible to book", member_id="M002")

    def test_04_missing_vehicle(self):
        self.reject("Vehicle ID is required", vehicle_id="")

    def test_05_unknown_vehicle(self):
        self.reject("Vehicle not found", vehicle_id="V999")

    def test_06_unavailable_vehicle(self):
        self.reject("Vehicle is unavailable", vehicle_id="V002")

    def test_07_missing_start(self):
        self.reject("Booking dates and times are required", start_time="")

    def test_08_invalid_start(self):
        self.reject("Invalid date or time format", start_time="bad")

    def test_09_past_start(self):
        self.reject("Booking cannot start in the past", start_time=self.at(-4320))

    def test_10_missing_end(self):
        self.reject("Booking dates and times are required", end_time="")

    def test_11_invalid_end(self):
        self.reject("Invalid date or time format", end_time="bad")

    def test_12_before_start(self):
        self.reject("End time must be after start time", end_time=self.at(-1))

    def test_13_equal_times(self):
        self.reject("End time must be after start time", end_time=self.at(0))

    def test_14_valid_booking(self):
        self.confirm()
