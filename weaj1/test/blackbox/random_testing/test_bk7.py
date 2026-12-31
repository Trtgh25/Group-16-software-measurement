import random
import unittest
from datetime import datetime, timedelta

from bookings.booking import BookingManager


class TestBK7Random(unittest.TestCase):

    def test_random_waiting_lists(self):
        rng = random.Random(17)

        for case in range(40):
            with self.subTest(case=case):
                manager = BookingManager()

                # Additional eligible member
                manager.members["M003"] = {"eligible": True}

                # Make both vehicles unavailable
                manager.vehicles["V001"]["available"] = False

                # Generate random booking date
                day = datetime.now() + timedelta(
                    days=rng.randint(1, 28)
                )

                start = day.strftime("%Y-%m-%d 10:00")
                end = day.strftime("%Y-%m-%d 12:00")

                # Randomise joining order
                pairs = [
                    ("M001", "V001"),
                    ("M003", "V001"),
                    ("M001", "V002"),
                    ("M003", "V002")
                ]

                rng.shuffle(pairs)

                for member, vehicle in pairs:
                    manager.manage_waiting_list(
                        member, vehicle, start, end
                    )

                self.assertEqual(len(manager.waiting_list), 4)

                # Attempt a random duplicate request
                member, vehicle = rng.choice(pairs)

                result = manager.manage_waiting_list(
                    member, vehicle, start, end
                )

                self.assertEqual(
                    result, "Already on the waiting list"
                )

                # Randomly release one vehicle
                released = rng.choice(["V001", "V002"])

                manager.vehicles[released]["available"] = True

                manager.notify_waiting_members()
                manager.notify_waiting_members()

                # Determine expected notifications
                expected = [
                    p for p in pairs if p[1] == released
                ]

                pending = [
                    p for p in pairs if p[1] != released
                ]

                notified = [
                    (n["member_id"], n["vehicle_id"])
                    for n in manager.notifications
                ]

                waiting = [
                    (r["member_id"], r["vehicle_id"])
                    for r in manager.waiting_list
                ]

                self.assertEqual(notified, expected)
                self.assertEqual(waiting, pending)