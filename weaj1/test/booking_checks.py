"""Shared checks for BK1. Times follow the local clock used by BookingManager."""
from copy import deepcopy
from datetime import datetime, timedelta
from unittest import TestCase

from bookings.booking import BookingManager


class BookingChecks(TestCase):
    def setUp(self):
        self.manager = BookingManager()
        self.start = (datetime.now() + timedelta(days=2)).replace(second=0, microsecond=0)
        self.request = dict(member_id="M001", vehicle_id="V001",
                            start_time=self.at(0), end_time=self.at(60))
        # Keep an earlier reservation so a failed request cannot silently clear it.
        self.confirm(start_time=self.at(-180), end_time=self.at(-120))

    def at(self, minutes):
        return (self.start + timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M")

    def confirm(self, **changes):
        request = {**self.request, **changes}
        before = deepcopy(self.manager.bookings)
        key = self.manager.create_booking(**request)
        self.assertIsInstance(key, str)
        self.assertTrue(key)
        self.assertNotIn(key, before)
        expected = dict(request, booking_id=key, status="confirmed")
        self.assertEqual(self.manager.bookings, {**before, key: expected})

    def reject(self, message, **changes):
        before = deepcopy(self.manager.bookings)
        result = self.manager.create_booking(**{**self.request, **changes})
        self.assertEqual(result, message)
        self.assertEqual(self.manager.bookings, before)
