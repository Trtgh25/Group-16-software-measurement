"""BK7 waiting list tests derived from a successful notification."""

from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import patch

from bookings.booking import BookingManager


class TestBK7Concolic(TestCase):

    def setUp(self):
        self.manager = BookingManager()
        self.start = datetime(2027, 1, 2, 10)

        self.clock = self.enterContext(
            patch("bookings.booking.datetime", wraps=datetime)
        )

        self.clock.now.return_value = self.start - timedelta(hours=1)

        self.rid = self.manager.manage_waiting_list(
            "M001", "V002", "2027-01-02 10:00", "2027-01-02 11:00"
        )

        self.assertEqual(self.pending(), [self.rid])

        self.clock.now.return_value = self.start - timedelta(seconds=1)
        self.manager.vehicles["V002"]["available"] = True

    def pending(self):
        return [
            r["request_id"] for r in self.manager.waiting_list
        ]

    def test_seed(self):
        # C01: vehicle available one second before expiry
        self.manager.notify_waiting_members()

        self.assertEqual(self.pending(), [])

        sent = self.manager.notifications

        self.assertEqual(
            [n["request_id"] for n in sent], [self.rid]
        )

        self.assertEqual(
            sent[0]["notified_at"], self.clock.now.return_value
        )

    def test_exact_expiry(self):
        # C02: move the clock forward by one second
        self.clock.now.return_value = self.start

        self.manager.notify_waiting_members()

        self.assertEqual(self.pending(), [])
        self.assertEqual(self.manager.notifications, [])

    def test_still_unavailable(self):
        # C03: keep the vehicle unavailable
        self.manager.vehicles["V002"]["available"] = False

        self.manager.notify_waiting_members()

        self.assertEqual(self.pending(), [self.rid])
        self.assertEqual(self.manager.notifications, [])

    def test_overlap_boundary(self):
        # C04: confirmed booking overlaps by one minute
        self.manager.bookings["B1"] = {
            "vehicle_id": "V002",
            "status": "confirmed",
            "start_time": "2027-01-02 10:59",
            "end_time": "2027-01-02 12:00"
        }

        self.manager.notify_waiting_members()

        self.assertEqual(self.pending(), [self.rid])
        self.assertEqual(self.manager.notifications, [])

        # C05: move the other booking to the requested end time
        self.manager.bookings["B1"]["start_time"] = "2027-01-02 11:00"

        self.manager.notify_waiting_members()

        self.assertEqual(self.pending(), [])

        sent = self.manager.notifications

        self.assertEqual(
            [n["request_id"] for n in sent], [self.rid]
        )