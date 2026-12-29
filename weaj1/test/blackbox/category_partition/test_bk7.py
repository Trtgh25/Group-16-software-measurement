import unittest
from copy import deepcopy
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import Mock, patch

from bookings.booking import BookingManager


class TestBK7Category(unittest.TestCase):

    def setUp(self):
        self.m = BookingManager()
        self.m.members["M003"] = {"eligible": True}

        # Control current time
        self.now = datetime(2027, 1, 10, 10, 0)

        clock = patch("bookings.booking.datetime", wraps=datetime)
        self.clock = clock.start()
        self.addCleanup(clock.stop)

        self.clock.now.return_value = self.now

    def at(self, minutes):
        return (self.now + timedelta(minutes=minutes)).strftime(
            "%Y-%m-%d %H:%M"
        )

    # Check unsuccessful requests
    def reject(self, expected, member="M001", vehicle="V002", **dates):
        before = deepcopy(self.m.waiting_list)

        result = self.m.manage_waiting_list(
            member, vehicle,
            dates.get("start", self.at(60)),
            dates.get("end", self.at(180))
        )

        self.assertEqual(result, expected)
        self.assertEqual(self.m.waiting_list, before)
        self.assertEqual(self.m.notifications, [])

    # Create a valid waiting request
    def join(self, vehicle="V002"):
        if vehicle == "V001":
            self.booking = self.m.create_booking(
                "M003", vehicle, self.at(60), self.at(180)
            )

            self.assertIn(self.booking, self.m.bookings)

        request = self.m.manage_waiting_list(
            "M001", vehicle, self.at(60), self.at(180)
        )

        self.assertEqual(len(self.m.waiting_list), 1)

        row = self.m.waiting_list[0]

        self.assertEqual(row["request_id"], request)
        self.assertEqual(row["member_id"], "M001")
        self.assertEqual(row["vehicle_id"], vehicle)
        self.assertEqual(row["start_time"], self.at(60))
        self.assertEqual(row["end_time"], self.at(180))
        self.assertEqual(row["requested_at"], self.now)
        self.assertEqual(self.m.notifications, [])

        return request

    # Test Case 1
    def test_01_missing_member(self):
        self.reject("Member not found", member=None)

    # Test Case 2
    def test_02_unknown_member(self):
        self.reject("Member not found", member="M999")

    # Test Case 3
    def test_03_ineligible(self):
        self.reject("Member is not eligible to book", member="M002")

    # Test Case 4
    def test_04_missing_vehicle(self):
        self.reject("Vehicle not found", vehicle=None)

    # Test Case 5
    def test_05_unknown_vehicle(self):
        self.reject("Vehicle not found", vehicle="V999")

    # Test Case 6
    def test_06_available_vehicle(self):
        self.reject(
            "Vehicle is available for this period",
            vehicle="V001"
        )

    # Test Case 7
    def test_07_missing_dates(self):
        self.reject(
            "Booking dates and times are required",
            start=None, end=None
        )

    # Test Case 8
    def test_08_invalid_format(self):
        self.reject("Invalid date or time format", start="tomorrow")

    # Test Case 9
    def test_09_past(self):
        self.reject(
            "Booking cannot start in the past",
            start=self.at(-60)
        )

    # Test Case 10
    def test_10_reversed(self):
        self.reject(
            "End time must be after start time",
            end=self.at(30)
        )

    # Test Case 11
    def test_11_too_short(self):
        self.reject(
            "Booking must last at least 30 minutes",
            end=self.at(80)
        )

    # Test Case 12
    def test_12_too_long(self):
        self.reject(
            "Booking cannot exceed 7 days",
            end=self.at(60 + 8 * 1440)
        )

    # Test Case 13
    def test_13_duplicate(self):
        self.join()
        self.reject("Already on the waiting list")

    # Test Case 14
    def test_14_wrong_owner(self):
        request = self.join()
        before = deepcopy(self.m.waiting_list)

        result = self.m.leave_waiting_list("M003", request)

        self.assertEqual(result, "You cannot remove this request")
        self.assertEqual(self.m.waiting_list, before)

    # Test Case 15
    def test_15_unknown_request(self):
        self.join()
        before = deepcopy(self.m.waiting_list)

        result = self.m.leave_waiting_list("M001", "unknown")

        self.assertEqual(result, "Waiting request not found")
        self.assertEqual(self.m.waiting_list, before)

    # Check requests remain pending
    def check_pending(self, vehicle):
        self.join(vehicle)

        before = deepcopy(self.m.waiting_list)

        self.m.notify_waiting_members()

        self.assertEqual(self.m.waiting_list, before)
        self.assertEqual(self.m.notifications, [])

    # Check successful removal
    def check_leave(self, vehicle):
        request = self.join(vehicle)

        self.assertEqual(
            self.m.leave_waiting_list("M001", request),
            request
        )

        self.assertEqual(self.m.waiting_list, [])
        self.assertEqual(self.m.notifications, [])

    # Check notification details
    def check_notice(self, request, vehicle):
        self.assertEqual(self.m.waiting_list, [])
        self.assertEqual(len(self.m.notifications), 1)

        notice = self.m.notifications[0]

        self.assertEqual(notice["request_id"], request)
        self.assertEqual(notice["member_id"], "M001")
        self.assertEqual(notice["vehicle_id"], vehicle)

    # Check expired requests
    def check_expiry(self, vehicle):
        self.join(vehicle)

        self.clock.now.return_value = (
            self.now + timedelta(minutes=61)
        )

        self.m.remove_expired_requests()

        self.assertEqual(self.m.waiting_list, [])
        self.assertEqual(self.m.notifications, [])

    # Test Case 16
    def test_16_unavailable_pending(self):
        self.check_pending("V002")

    # Test Case 17
    def test_17_unavailable_leave(self):
        self.check_leave("V002")

    # Test Case 18
    def test_18_unavailable_notify(self):
        request = self.join("V002")

        self.m.vehicles["V002"]["available"] = True
        self.m.notify_waiting_members()

        self.check_notice(request, "V002")

    # Test Case 19
    def test_19_unavailable_expiry(self):
        self.check_expiry("V002")

    # Test Case 20
    def test_20_clash_pending(self):
        self.check_pending("V001")

    # Test Case 21
    def test_21_clash_leave(self):
        self.check_leave("V001")

    # Test Case 22
    def test_22_clash_notify(self):
        request = self.join("V001")

        pricing = Mock()

        pricing.calcTimeCharge.return_value = {
            "timeCharge": Decimal("8.00")
        }

        pricing.calcCancelFee.return_value = {
            "feeAmt": Decimal("4.00"),
            "feePct": 50
        }

        with patch.dict("sys.modules", {"pricing": pricing}):
            result = self.m.cancel_booking(self.booking, "M003")

        self.assertEqual(result, self.booking)

        self.check_notice(request, "V001")

    # Test Case 23
    def test_23_clash_expiry(self):
        self.check_expiry("V001")