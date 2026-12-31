from weaj1.test.booking_checks import BookingChecks


class TestBK3Boundary(BookingChecks):

    def setUp(self):
        super().setUp()

        # Create an existing two hour booking
        self.confirm(start_time=self.at(0), end_time=self.at(120))

    # Test around the start of an existing booking
    def test_end_one_minute_before(self):
        self.confirm(start_time=self.at(-60), end_time=self.at(-1))

    def test_end_at_start(self):
        self.confirm(start_time=self.at(-60), end_time=self.at(0))

    def test_end_one_minute_after(self):
        self.reject(
            "Vehicle is already booked for this period",
            start_time=self.at(-60),
            end_time=self.at(1)
        )

    # Test around the end of an existing booking
    def test_start_one_minute_before(self):
        self.reject(
            "Vehicle is already booked for this period",
            start_time=self.at(119),
            end_time=self.at(180)
        )

    def test_start_at_end(self):
        self.confirm(start_time=self.at(120), end_time=self.at(180))

    def test_start_one_minute_after(self):
        self.confirm(start_time=self.at(121), end_time=self.at(180))