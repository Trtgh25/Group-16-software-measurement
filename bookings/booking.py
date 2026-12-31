from datetime import datetime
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

        # Check if booking dates are provided
        if not start_time or not end_time:
            return "Booking dates and times are required"

        # convert booking dates into datetime objects
        try:
            start = datetime.strptime(start_time, "%Y-%m-%d %H:%M")
            end = datetime.strptime(end_time, "%Y-%m-%d %H:%M")

        except (ValueError, TypeError):
            return "Invalid date or time format"

        # Reject bookings in the past
        if start < datetime.now():
            return "Booking cannot start in the past"

        # Check booking duration
        if end <= start:
            return "End time must be after start time"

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
    def validate_booking_window(self, start_time, end_time):
        pass

    # BK3
    def check_booking_clash(self, member_id, vehicle_id, start_time, end_time):
        pass

    # BK4
    def view_booking_history(self, member_id, filters=None):
        pass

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