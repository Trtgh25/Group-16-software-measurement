from random import Random
from weaj1.test.booking_checks import BookingChecks


class TestBK3Random(BookingChecks):

    def test_random_booking_clashes(self):
        rng = Random(3095)

        self.manager.bookings.clear()

        # Create an existing two hour booking
        self.confirm(start_time=self.at(0), end_time=self.at(120))

        for i in range(40):

            # Generate random booking periods
            start = rng.randint(-180, 240)
            duration = rng.randint(30, 180)
            end = start + duration

            with self.subTest(i=i, start=start, end=end):

                clash = self.manager.check_booking_clash(
                    "V001", self.at(start), self.at(end)
                )

                # A booking is separate if it ends before or starts after the existing booking
                expected = not (end <= 0 or start >= 120)

                self.assertEqual(clash, expected)