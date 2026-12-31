from datetime import datetime, timedelta
from random import Random
from unittest import TestCase
from bookings.booking import BookingManager


class TestBK2Random(TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.now = datetime(2027, 1, 1, 10, 0)

    def test_random_booking_windows(self):
        rng = Random(3095)

        for i in range(40):

            # Generate random start times and durations
            advance = rng.randint(-5, 40)
            duration = rng.randint(-60, 12000)

            start = self.now + timedelta(days=advance)
            end = start + timedelta(minutes=duration)

            with self.subTest(i=i, advance=advance, duration=duration):

                valid, message = self.manager.validate_booking_window(
                    start.strftime("%Y-%m-%d %H:%M"),
                    end.strftime("%Y-%m-%d %H:%M"),
                    now=self.now
                )

                expected = (
                    0 <= advance <= 30
                    and 30 <= duration <= 10080
                )

                self.assertEqual(valid, expected)