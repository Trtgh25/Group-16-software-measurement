from random import Random
from unittest import TestCase
from bookings.booking import BookingManager


class TestBK4Random(TestCase):

    def test_random_filters(self):
        rng = Random(3095)
        manager = BookingManager()

        statuses = ["confirmed", "cancelled", "completed"]
        vehicles = ["V001", "V002"]
        members = ["M001", "M002"]

        # Generate 20 random bookings
        for i in range(1, 21):
            booking_id = f"B{i:03}"
            date = f"2027-01-{i:02}"

            manager.bookings[booking_id] = {
                "booking_id": booking_id,
                "member_id": rng.choice(members),
                "vehicle_id": rng.choice(vehicles),
                "start_time": date + " 10:00",
                "end_time": date + " 12:00",
                "status": rng.choice(statuses)
            }

        # Test 40 random filter combinations
        for i in range(40):
            member = rng.choice(members)
            status = rng.choice(statuses)
            vehicle = rng.choice(vehicles)

            start = rng.randint(1, 15)
            end = rng.randint(start, 20)

            filters = {
                "status": status,
                "vehicle_id": vehicle,
                "start_date": f"2027-01-{start:02}",
                "end_date": f"2027-01-{end:02}"
            }

            with self.subTest(i=i, filters=filters):

                result = manager.view_booking_history(member, filters)

                # Find the expected bookings
                expected = []

                for day in range(start, end + 1):
                    booking = manager.bookings[f"B{day:03}"]

                    if (booking["member_id"] == member
                            and booking["status"] == status
                            and booking["vehicle_id"] == vehicle):
                        expected.append(booking)

                if expected:
                    self.assertEqual(result, expected)
                else:
                    self.assertEqual(result, "No bookings found")