from datetime import datetime, timedelta
from uuid import uuid4

class BookingManager:
    """Manages vehicle bookings for the car sharing system."""

    def __init__(self):
        self.bookings = {}

        self.members = {
            "M001": {"eligible": True},
            "M002": {"eligible": False}
        }

        self.vehicles = {
            "V001": {"available": True},
            "V002": {"available": False}
        }

    # BK1
    def create_booking(self, member_id, vehicle_id, start_time, end_time):

        """Create a vehicle booking and return its ID or a validation error."""

        # check the member ID
        if not member_id:
            return "Member ID is required"

        if member_id not in self.members:
            return "Member not found"

        # Check member eligibility
        if not self.members[member_id]["eligible"]:
            return "Member is not eligible to book"

        # check vehicle ID
        if not vehicle_id:
            return "Vehicle ID is required"

        if vehicle_id not in self.vehicles:
            return "Vehicle not found"

        # check vehicle availability
        if not self.vehicles[vehicle_id]["available"]:
            return "Vehicle is unavailable"

        # Validate booking dates and duration
        valid, message = self.validate_booking_window(start_time, end_time)

        if not valid:
            return message

        # Check for booking clashes
        if self.check_booking_clash(vehicle_id, start_time, end_time):
            return "Vehicle is already booked for this period"

        # Generate a booking ID
        booking_id = str(uuid4())

        # Store confirmed booking
        self.bookings[booking_id] = {
            "booking_id": booking_id,
            "member_id": member_id,
            "vehicle_id": vehicle_id,
            "start_time": start_time,
            "end_time": end_time,
            "status": "confirmed"
        }

        return booking_id

    # BK2
    def validate_booking_window(self, start_time, end_time, *, now=None):

        # Check both dates are provided
        if not start_time or not end_time:
            return False, "Booking dates and times are required"

        fmt = "%Y-%m-%d %H:%M"

        try:
            start = datetime.strptime(start_time, fmt)
            end = datetime.strptime(end_time, fmt)

        except (ValueError, TypeError):
            return False, "Invalid date or time format"

        if start.strftime(fmt) != start_time or end.strftime(fmt) != end_time:
            return False, "Invalid date or time format"

        if now is None:
            now = datetime.now()

        # Reject past bookings
        if start < now:
            return False, "Booking cannot start in the past"

        if end <= start:
            return False, "End time must be after start time"

        duration = end - start

        # Minimum booking duration
        if duration < timedelta(minutes=30):
            return False, "Booking must last at least 30 minutes"

        # Maximum booking duration
        if duration > timedelta(days=7):
            return False, "Booking cannot exceed 7 days"

        # Advance booking limit
        if start - now > timedelta(days=30):
            return False, "Booking cannot start more than 30 days in advance"

        return True, "Valid booking period"

    # BK3
    # BK3
    def check_booking_clash(self, vehicle_id, start_time, end_time):

        # Check that the vehicle exists
        if not isinstance(vehicle_id, str) or vehicle_id not in self.vehicles:
            raise ValueError("Vehicle not found")

        fmt = "%Y-%m-%d %H:%M"

        # Convert requested times before comparing them
        try:
            start = datetime.strptime(start_time, fmt)
            end = datetime.strptime(end_time, fmt)
        except (TypeError, ValueError) as error:
            raise ValueError("Invalid date or time format") from error

        # Check the requested booking period
        if end <= start:
            raise ValueError("End time must be after start time")

        for booking in self.bookings.values():

            # Ignore bookings for other vehicles
            if booking["vehicle_id"] != vehicle_id:
                continue

            # Ignore cancelled and completed bookings
            if booking["status"] in ("cancelled", "completed"):
                continue

            booked_start = datetime.strptime(booking["start_time"], fmt)
            booked_end = datetime.strptime(booking["end_time"], fmt)

            # Check the existing booking period
            if booked_end <= booked_start:
                raise ValueError("Invalid stored booking period")

            # Consecutive bookings are allowed
            if start < booked_end and end > booked_start:
                return True

        return False

    # BK4
    def view_booking_history(self, member_id, filters=None):

        # Check member ID
        if not member_id:
            return "Member ID is required"

        if not isinstance(member_id, str) or member_id not in self.members:
            return "Member not found"

        if filters is None:
            filters = {}

        # Check selected filters
        allowed = {"start_date", "end_date", "status", "vehicle_id"}

        if not isinstance(filters, dict) or filters.keys() - allowed:
            return "Invalid filters"

        # Validate date format
        for key in ("start_date", "end_date"):
            if key in filters:
                value = filters[key]

                try:
                    date = datetime.strptime(value, "%Y-%m-%d")
                except (TypeError, ValueError):
                    return "Invalid date format"

                if date.date().isoformat() != value:
                    return "Invalid date format"

        start = filters.get("start_date")
        end = filters.get("end_date")

        if start and end and start > end:
            return "Invalid date range"

        # Validate booking status
        status = filters.get("status")

        if "status" in filters and status not in (
                "confirmed",
                "cancelled",
                "completed"
        ):
            return "Invalid booking status"

        # Validate vehicle ID
        vehicle = filters.get("vehicle_id")

        if "vehicle_id" in filters:
            if not isinstance(vehicle, str) or vehicle not in self.vehicles:
                return "Invalid vehicle ID"

        history = []

        # Find bookings belonging to the member
        for booking in self.bookings.values():

            if booking["member_id"] != member_id:
                continue

            booking_date = booking["start_time"][:10]

            # Apply selected filters
            if start and booking_date < start:
                continue

            if end and booking_date > end:
                continue

            if status and booking["status"] != status:
                continue

            if vehicle and booking["vehicle_id"] != vehicle:
                continue

            history.append(booking.copy())

        if not history:
            return "No bookings found"

        # Display bookings in chronological order
        return sorted(history, key=lambda booking: booking["start_time"])

    # BK5
    def modify_booking(self, booking_id, member_id, new_details):
        pass

    # BK6
    def cancel_booking(self, booking_id, member_id):
        pass

    # BK7
    def manage_waiting_list(self, member_id, vehicle_id, start_time, end_time):
        pass

    # BK8
    def process_collection(self, booking_id, member_id):
        pass

    # BK9
    def process_return(self, booking_id, vehicle_id, return_mileage):
        pass