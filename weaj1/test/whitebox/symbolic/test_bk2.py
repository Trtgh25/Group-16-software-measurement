"""BK2 manual symbolic tests. Each path passes the earlier checks."""
from datetime import datetime
from unittest import TestCase

from bookings.booking import BookingManager


class TestBK2Symbolic(TestCase):

    def setUp(self):
        self.now = datetime(2027, 1, 1, 10, 0)
        self.validate = BookingManager().validate_booking_window

    def test_input_paths(self):
        start = "2027-01-02 10:00"
        end = "2027-01-02 11:00"
        missing = "Booking dates and times are required"
        invalid = "Invalid date or time format"

        # P1 and P2: a required value is missing
        # P3 and P4: parsing fails
        # P5 and P6: parsing succeeds but formatting changes the input
        cases = [
            ("P1", "", end, missing),
            ("P2", start, "", missing),
            ("P3", "bad", end, invalid),
            ("P4", start, "bad", invalid),
            ("P5", "2027-1-02 10:00", end, invalid),
            ("P6", start, "2027-01-2 11:00", invalid),
        ]

        for path, s, e, message in cases:
            with self.subTest(path=path):
                self.assertEqual(
                    self.validate(s, e, now=self.now),
                    (False, message)
                )

    def test_time_paths(self):
        # N = now, S = start, E = end, D = E - S
        def check(s, e, expected):
            self.assertEqual(self.validate(s, e, now=self.now), expected)

        # P7: S < N
        check("2027-01-01 09:59", "2027-01-01 11:00",
              (False, "Booking cannot start in the past"))

        # P8: S >= N and E <= S
        start = "2027-01-02 10:00"
        check(start, start,
              (False, "End time must be after start time"))

        # P9: 0 < D < 30 minutes
        check(start, "2027-01-02 10:29",
              (False, "Booking must last at least 30 minutes"))

        # P10: D > 7 days
        check(start, "2027-01-09 10:01",
              (False, "Booking cannot exceed 7 days"))

        # P11: valid D and S - N > 30 days
        check("2027-01-31 10:01", "2027-01-31 11:01",
              (False, "Booking cannot start more than 30 days in advance"))

        # P12: valid D and 0 <= S - N <= 30 days
        check("2027-01-31 10:00", "2027-01-31 10:30",
              (True, "Valid booking period"))