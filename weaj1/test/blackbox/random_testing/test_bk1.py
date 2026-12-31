"""Lecture 8. Constrained random inputs from a repeatable seed."""
from random import Random
from weaj1.test.booking_checks import BookingChecks


class TestRandom(BookingChecks):
    def test_random_requests(self):
        rng = Random(3095)
        for i in range(40):
            # Use disjoint slots so a previous success cannot cause a clash.
            start = 120 * i
            end = start + rng.randint(30, 90)
            with self.subTest(i=i):
                request = dict(start_time=self.at(start), end_time=self.at(end))
                choice = rng.randrange(4)
                if choice == 0:
                    self.confirm(**request)
                elif choice == 1:
                    self.reject("Member not found", member_id=f"M{rng.randint(100,999)}", **request)
                elif choice == 2:
                    self.reject("Vehicle is unavailable", vehicle_id="V002", **request)
                else:
                    request["end_time"] = self.at(start - rng.randint(0, 30))
                    self.reject("End time must be after start time", **request)
