import unittest
from datetime import datetime, timedelta

from bookings.booking import BookingManager


class TestBK7Equivalence(unittest.TestCase):

    def setUp(self):
        self.manager = BookingManager()

        # Additional eligible member
        self.manager.members["M003"] = {"eligible": True}

        self.day = datetime.now() + timedelta(days=2)
        self.start = self.day.strftime("%Y-%m-%d 10:00")
        self.end = self.day.strftime("%Y-%m-%d 12:00")

    def join(self, member="M001", vehicle="V002"):
        return self.manager.manage_waiting_list(
            member, vehicle, self.start, self.end
        )

    # Invalid member and vehicle IDs
    def test_invalid_ids(self):
        cases = [
            (None, "V002", "Member not found"),
            ("M999", "V002", "Member not found"),
            ("M002", "V002", "Member is not eligible to book"),
            ("M001", None, "Vehicle not found"),
            ("M001", "V999", "Vehicle not found")
        ]

        for member, vehicle, expected in cases:
            with self.subTest(member=member, vehicle=vehicle):
                self.assertEqual(
                    self.join(member, vehicle), expected
                )
                self.assertEqual(self.manager.waiting_list, [])

    # Invalid booking periods
    def test_invalid_periods(self):
        cases = [
            (None, self.end, "Booking dates and times are required"),
            ("invalid", self.end, "Invalid date or time format"),
            (self.end, self.start, "End time must be after start time")
        ]

        for start, end, expected in cases:
            with self.subTest(start=start):
                result = self.manager.manage_waiting_list(
                    "M001", "V002", start, end
                )

                self.assertEqual(result, expected)
                self.assertEqual(self.manager.waiting_list, [])

    # Vehicle already available
    def test_available_vehicle(self):
        self.assertEqual(
            self.join(vehicle="V001"),
            "Vehicle is available for this period"
        )

        self.assertEqual(self.manager.waiting_list, [])

    # Vehicle booked by another member
    def test_booked_vehicle(self):
        booking = self.manager.create_booking(
            "M001", "V001", self.start, self.end
        )

        self.assertIn(booking, self.manager.bookings)

        request = self.join("M003", "V001")

        self.assertEqual(
            self.manager.waiting_list[0]["request_id"], request
        )

    # Duplicate waiting request
    def test_duplicate(self):
        first = self.join()

        self.assertEqual(
            self.join(), "Already on the waiting list"
        )

        self.assertEqual(len(self.manager.waiting_list), 1)

        self.assertEqual(
            self.manager.waiting_list[0]["request_id"], first
        )

    # Same member requesting a different period
    def test_different_period(self):
        first = self.join()

        self.end = self.day.strftime("%Y-%m-%d 14:00")

        second = self.join()

        self.assertNotEqual(first, second)
        self.assertEqual(len(self.manager.waiting_list), 2)

    # Successfully leave waiting list
    def test_leave(self):
        request = self.join()

        self.assertEqual(
            self.manager.leave_waiting_list("M001", request),
            request
        )

        self.assertEqual(self.manager.waiting_list, [])

    # Attempt to remove another member's request
    def test_wrong_owner(self):
        request = self.join()

        result = self.manager.leave_waiting_list("M003", request)

        self.assertEqual(
            result, "You cannot remove this request"
        )

        self.assertEqual(
            self.manager.waiting_list[0]["request_id"], request
        )

    # Unknown waiting request
    def test_unknown_request(self):
        result = self.manager.leave_waiting_list(
            "M001", "unknown"
        )

        self.assertEqual(result, "Waiting request not found")

    # Notifications sent in joining order
    def test_notification_order(self):
        first = self.join("M003")
        second = self.join("M001")

        self.manager.notify_waiting_members()

        self.assertEqual(self.manager.notifications, [])
        self.assertEqual(len(self.manager.waiting_list), 2)

        # Make vehicle available
        self.manager.vehicles["V002"]["available"] = True

        self.manager.notify_waiting_members()
        self.manager.notify_waiting_members()

        notices = self.manager.notifications

        self.assertEqual(
            [n["request_id"] for n in notices], [first, second]
        )

        self.assertEqual(
            [n["member_id"] for n in notices], ["M003", "M001"]
        )

        self.assertEqual(self.manager.waiting_list, [])