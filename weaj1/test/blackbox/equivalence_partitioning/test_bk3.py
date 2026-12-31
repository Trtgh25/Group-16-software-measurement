from weaj1.test.booking_checks import BookingChecks


class TestBK3Equivalence(BookingChecks):

    def setUp(self):
        super().setUp()

        self.manager.bookings.clear()

        # Create an existing two hour booking
        self.confirm(start_time=self.at(0), end_time=self.at(120))

        self.booking_id = next(iter(self.manager.bookings))
        self.clash = "Vehicle is already booked for this period"

    def test_identical_booking(self):
        self.reject(self.clash, start_time=self.at(0),
                    end_time=self.at(120))

    def test_partial_overlap_start(self):
        self.reject(self.clash, start_time=self.at(-60),
                    end_time=self.at(60))

    def test_partial_overlap_end(self):
        self.reject(self.clash, start_time=self.at(60),
                    end_time=self.at(180))

    def test_booking_inside_existing(self):
        self.reject(self.clash, start_time=self.at(30),
                    end_time=self.at(90))

    def test_booking_surrounds_existing(self):
        self.reject(self.clash, start_time=self.at(-60),
                    end_time=self.at(180))

    def test_separate_booking(self):
        self.confirm(start_time=self.at(180), end_time=self.at(240))

    def test_different_vehicle(self):
        self.manager.vehicles["V003"] = {"available": True}

        self.confirm(vehicle_id="V003", start_time=self.at(0),
                     end_time=self.at(120))

    def test_cancelled_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "cancelled"

        self.confirm(start_time=self.at(0), end_time=self.at(120))

    def test_completed_booking(self):
        self.manager.bookings[self.booking_id]["status"] = "completed"

        self.confirm(start_time=self.at(0), end_time=self.at(120))