from itertools import product
from weaj1.test.booking_checks import BookingChecks


class TestBK3Category(BookingChecks):

    def test_booking_combinations(self):

        vehicles = ["V001", "V003"]
        statuses = ["confirmed", "cancelled", "completed"]

        periods = {
            "overlapping": (60, 180),
            "consecutive": (120, 180),
            "separate": (180, 240)
        }

        self.manager.vehicles["V003"] = {"available": True}

        # Generate all 18 category combinations
        combinations = product(vehicles, statuses, periods)

        for case, (vehicle, status, period) in enumerate(combinations, 1):

            with self.subTest(case=case, vehicle=vehicle,
                              status=status, period=period):

                # Reset bookings for each test case
                self.manager.bookings.clear()

                # Create an existing two hour booking
                self.confirm(start_time=self.at(0),
                             end_time=self.at(120))

                booking_id = next(iter(self.manager.bookings))
                self.manager.bookings[booking_id]["status"] = status

                start, end = periods[period]

                # Only test case 1 should clash
                if case == 1:
                    self.reject(
                        "Vehicle is already booked for this period",
                        vehicle_id=vehicle,
                        start_time=self.at(start),
                        end_time=self.at(end)
                    )
                else:
                    self.confirm(
                        vehicle_id=vehicle,
                        start_time=self.at(start),
                        end_time=self.at(end)
                    )