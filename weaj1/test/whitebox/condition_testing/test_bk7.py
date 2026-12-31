import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from bookings.booking import BookingManager


class TestBK7Condition(unittest.TestCase):

    def setUp(self):
        self.m = BookingManager()
        self.m.members["M003"] = {"eligible": True}
        self.m.vehicles["V001"]["available"] = False

        day = datetime.now() + timedelta(days=2)
        self.start = day.strftime("%Y-%m-%d 10:00")
        self.end = day.strftime("%Y-%m-%d 12:00")

    # Test each duplicate detection condition separately
    def test_duplicate_conditions(self):
        original = ["M001", "V002", self.start, self.end]

        cases = [
            (0, "M003"),
            (1, "V001"),
            (2, self.start.replace("10:00", "11:00")),
            (3, self.end.replace("12:00", "13:00")),
            (None, None)
        ]

        for field, value in cases:
            with self.subTest(field=field):
                self.m.waiting_list.clear()

                first = self.m.manage_waiting_list(*original)
                self.assertEqual(len(self.m.waiting_list), 1)

                other = original.copy()

                if field is not None:
                    other[field] = value

                result = self.m.manage_waiting_list(*other)

                if field is None:
                    self.assertEqual(
                        result, "Already on the waiting list"
                    )
                    self.assertEqual(len(self.m.waiting_list), 1)

                else:
                    self.assertNotEqual(first, result)
                    self.assertEqual(len(self.m.waiting_list), 2)

    # Test notification conditions
    def test_notification_conditions(self):
        request = self.m.manage_waiting_list(
            "M001", "V002", self.start, self.end
        )

        vehicle = self.m.vehicles.pop("V002")

        with patch.object(self.m, "check_booking_clash") as clash:

            # Missing vehicle
            self.m.notify_waiting_members()
            clash.assert_not_called()
            self.assertEqual(len(self.m.waiting_list), 1)

            # Unavailable vehicle
            self.m.vehicles["V002"] = vehicle
            self.m.notify_waiting_members()
            clash.assert_not_called()
            self.assertEqual(len(self.m.waiting_list), 1)

            # Available vehicle with booking clash
            vehicle["available"] = True
            clash.return_value = True
            self.m.notify_waiting_members()

            clash.assert_called_once_with(
                "V002", self.start, self.end
            )

            self.assertEqual(len(self.m.waiting_list), 1)
            self.assertEqual(self.m.notifications, [])

            # Available vehicle without booking clash
            clash.return_value = False
            self.m.notify_waiting_members()

            self.assertEqual(self.m.waiting_list, [])
            self.assertEqual(len(self.m.notifications), 1)

            self.assertEqual(
                self.m.notifications[0]["request_id"], request
            )