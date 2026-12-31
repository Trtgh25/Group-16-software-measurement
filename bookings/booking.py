from datetime import datetime, timedelta
from uuid import uuid4

class BookingManager:
    """Manages vehicle bookings for the car sharing system."""

    def __init__(self):
        self.bookings = {}
        self.waiting_list = []
        self.notifications = []

        self.members = {
            "M001": {"eligible": True},
            "M002": {"eligible": False}
        }

        self.vehicles = {
            "V001": {
                "available": True,
                "category": "economy",
                "mileage": 15000
            },
            "V002": {
                "available": False,
                "category": "standard",
                "mileage": 25000
            },
            "V003": {
                "available": True,
                "category": "premium",
                "mileage": 10000
            }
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
    def check_booking_clash(
        self, vehicle_id, start_time, end_time,
        *, exclude_booking_id=None
    ):

        # Check existing bookings
        for booking_id, booking in self.bookings.items():

            # Ignore the booking being modified
            if booking_id == exclude_booking_id:
                continue

            # Ignore bookings for other vehicles
            if booking["vehicle_id"] != vehicle_id:
                continue

            # Ignore bookings that no longer reserve the vehicle
            if booking["status"] in ("cancelled", "completed", "no_show"):
                continue

            # Check for overlapping booking times
            if start_time < booking["end_time"] and end_time > booking["start_time"]:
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
                "completed",
                "active",
                "no_show"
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

        # Check booking ID
        if not isinstance(booking_id, str) or booking_id not in self.bookings:
            return "Booking not found"

        booking = self.bookings[booking_id]

        # Check booking ownership
        if booking["member_id"] != member_id:
            return "You cannot modify this booking"

        fmt = "%Y-%m-%d %H:%M"
        now = datetime.now()

        # Only allow upcoming confirmed bookings
        if booking["status"] != "confirmed" or datetime.strptime(
                booking["start_time"], fmt
        ) <= now:
            return "Only upcoming confirmed bookings can be modified"

        # Check which details are being changed
        allowed = {"vehicle_id", "start_time", "end_time"}

        if not isinstance(
                new_details,
                dict
        ) or not new_details or new_details.keys() - allowed:
            return "Invalid booking changes"

        # Create a copy containing the proposed changes
        updated = {**booking, **new_details}

        vehicle_id = updated["vehicle_id"]
        start = updated["start_time"]
        end = updated["end_time"]

        # Validate booking times using BK2
        valid, message = self.validate_booking_window(start, end, now=now)

        if not valid:
            return message

        # Check vehicle availability
        if not isinstance(vehicle_id, str) or vehicle_id not in self.vehicles:
            return "Vehicle not found"

        vehicle = self.vehicles[vehicle_id]

        if not vehicle["available"]:
            return "Vehicle is unavailable"

        # Check for clashes using BK3
        if self.check_booking_clash(
                vehicle_id, start, end, exclude_booking_id=booking_id
        ):
            return "Vehicle is already booked for this period"

        # Recalculate the booking price
        try:
            from pricing import calcTimeCharge
        except ImportError:
            return "Pricing is unavailable"

        try:
            quote = calcTimeCharge(
                vehicle.get("category"),
                datetime.strptime(start, fmt),
                datetime.strptime(end, fmt)
            )
        except ValueError as error:
            return str(error)

        updated["price"] = quote["timeCharge"]

        # Save changes using the original booking ID
        self.bookings[booking_id] = updated

        # Check waiting list after modification
        self.notify_waiting_members()

        return booking_id

    # BK6
    def cancel_booking(self, booking_id, member_id):
        """Cancel an upcoming booking and calculate cancellation fees."""

        # Check booking ID
        if not isinstance(booking_id, str) or booking_id not in self.bookings:
            return "Booking not found"

        booking = self.bookings[booking_id]

        # Check booking ownership
        if booking["member_id"] != member_id:
            return "You cannot cancel this booking"

        # Check booking status
        if booking["status"] != "confirmed":
            return "Only confirmed bookings can be cancelled"

        fmt = "%Y-%m-%d %H:%M"
        now = datetime.now()
        start = datetime.strptime(booking["start_time"], fmt)
        end = datetime.strptime(booking["end_time"], fmt)

        # Check cancellation period
        if start <= now:
            return "Booking has already started"

        # Load pricing functions
        try:
            from pricing import calcTimeCharge, calcCancelFee
        except ImportError:
            return "Pricing is unavailable"

        try:
            # Calculate original charge if not already stored
            price = booking.get("price")

            if price is None:
                vehicle = self.vehicles.get(booking["vehicle_id"])

                if vehicle is None:
                    return "Vehicle not found"

                quote = calcTimeCharge(
                    vehicle.get("category"), start, end
                )
                price = quote["timeCharge"]

            # Calculate cancellation charges using PB5
            charges = calcCancelFee(price, start, now)

        except ValueError as error:
            return str(error)

        # Update booking after successful validation
        self.bookings[booking_id] = {
            **booking,
            "status": "cancelled",
            "cancelled_at": now.isoformat(sep=" "),
            "price": price,
            "cancellation_fee": charges["feeAmt"],
                        "cancellation_percentage": charges["feePct"]
        }

        # Check waiting list after cancellation
        self.notify_waiting_members()

        return booking_id

    # BK7
    def manage_waiting_list(self, member_id, vehicle_id, start_time, end_time):

        # Check member ID and eligibility
        if not isinstance(member_id, str) or member_id not in self.members:
            return "Member not found"

        if not self.members[member_id]["eligible"]:
            return "Member is not eligible to book"

        # Check vehicle ID
        if not isinstance(vehicle_id, str) or vehicle_id not in self.vehicles:
            return "Vehicle not found"

        # Validate requested booking period
        valid, message = self.validate_booking_window(start_time, end_time)

        if not valid:
            return message

        self.remove_expired_requests()

        # Check whether the vehicle is already available
        if self.vehicles[vehicle_id]["available"] and not self.check_booking_clash(
                vehicle_id, start_time, end_time
        ):
            return "Vehicle is available for this period"

        # Reject duplicate requests
        for request in self.waiting_list:
            if (request["member_id"] == member_id
                    and request["vehicle_id"] == vehicle_id
                    and request["start_time"] == start_time
                    and request["end_time"] == end_time):
                return "Already on the waiting list"

        # Create waiting list request
        request_id = str(uuid4())

        self.waiting_list.append({
            "request_id": request_id,
            "member_id": member_id,
            "vehicle_id": vehicle_id,
            "start_time": start_time,
            "end_time": end_time,
            "requested_at": datetime.now()
        })

        return request_id

    # Remove requests whose booking period has started
    def remove_expired_requests(self):
        now = datetime.now()

        self.waiting_list = [
            request for request in self.waiting_list
            if datetime.strptime(
                request["start_time"], "%Y-%m-%d %H:%M"
            ) > now
        ]

    # Allow members to leave the waiting list
    def leave_waiting_list(self, member_id, request_id):
        self.remove_expired_requests()

        for request in self.waiting_list:
            if request["request_id"] == request_id:

                if request["member_id"] != member_id:
                    return "You cannot remove this request"

                self.waiting_list.remove(request)
                return request_id

        return "Waiting request not found"

    # Notify waiting members in joining order
    def notify_waiting_members(self):
        self.remove_expired_requests()

        pending = []

        for request in self.waiting_list:
            vehicle_id = request["vehicle_id"]
            vehicle = self.vehicles.get(vehicle_id)

            if not vehicle or not vehicle["available"] or self.check_booking_clash(
                    vehicle_id, request["start_time"], request["end_time"]
            ):
                pending.append(request)

            else:
                self.notifications.append({
                    **request,
                    "notified_at": datetime.now(),
                    "message": "Vehicle is available for your requested period"
                })

        self.waiting_list = pending

    # BK8
    def process_collection(self, booking_id, member_id):

        # Check booking ID
        if not isinstance(booking_id, str) or booking_id not in self.bookings:
            return "Booking not found"

        # Check member ID
        if not isinstance(member_id, str) or member_id not in self.members:
            return "Member not found"

        booking = self.bookings[booking_id]

        # Check booking ownership
        if booking["member_id"] != member_id:
            return "Member does not match booking"

        # Check booking status
        if booking["status"] != "confirmed":
            return "Only confirmed bookings can be collected"

        fmt = "%Y-%m-%d %H:%M"
        start = datetime.strptime(booking["start_time"], fmt)
        end = datetime.strptime(booking["end_time"], fmt)
        now = datetime.now()

        # Reject early collection
        if now < start:
            return "Too early to collect vehicle"

        vehicle = self.vehicles.get(booking["vehicle_id"])

        # Record missed collection
        if now > start + timedelta(minutes=30) or now >= end:
            booking.update(
                status="no_show",
                no_show_at=now.strftime(fmt)
            )

            self.notify_waiting_members()

            self._price_no_show(booking, start, end, now, vehicle)

            return "No show recorded"

        # Check vehicle availability
        if not vehicle or not vehicle["available"]:
            return "Vehicle is unavailable"

        # Check starting mileage
        mileage = vehicle.get("mileage")

        if type(mileage) is not int or mileage < 0:
            return "Invalid starting mileage"

        # Record successful collection
        booking.update(
            status="active",
            collected_at=now.strftime(fmt),
            start_mileage=mileage
        )

        return booking_id

    # Calculate no show charges using PB5
    def _price_no_show(self, booking, start, end, now, vehicle):
        try:
            from pricing import calcTimeCharge, calcCancelFee

            price = booking.get("price")

            if price is None:
                category = vehicle.get("category") if vehicle else None

                price = calcTimeCharge(
                    category, start, end
                )["timeCharge"]

            charge = calcCancelFee(
                price, start, now, noShow=True
            )

        except (ImportError, ValueError) as error:
            booking["billing_status"] = "pending"
            booking["billing_error"] = str(error)
            return

        booking.update(
            price=price,
            no_show_fee=charge["feeAmt"],
            billing_status="calculated"
        )

    # BK9
    def process_return(self, booking_id, vehicle_id, return_mileage):

        # Check booking ID
        if not isinstance(booking_id, str) or booking_id not in self.bookings:
            return "Booking not found"

        # Check vehicle ID
        if not isinstance(vehicle_id, str) or vehicle_id not in self.vehicles:
            return "Vehicle not found"

        booking = self.bookings[booking_id]
        vehicle = self.vehicles[vehicle_id]

        # Check vehicle matches booking
        if booking["vehicle_id"] != vehicle_id:
            return "Vehicle does not match booking"

        # Only active bookings can be returned
        if booking["status"] != "active":
            return "Only active bookings can be returned"

        # Validate return mileage
        if type(return_mileage) is not int or return_mileage < 0:
            return "Invalid return mileage"

        start = booking["start_mileage"]

        if return_mileage < start or return_mileage < vehicle["mileage"]:
            return "Mileage cannot decrease"

        # Validate return time
        fmt = "%Y-%m-%d %H:%M"

        collected = datetime.strptime(booking["collected_at"], fmt)
        due = datetime.strptime(booking["end_time"], fmt)
        now = datetime.now()

        if now < collected:
            return "Return cannot be before collection"

        # Complete booking
        booking.update(
            status="completed",
            returned_at=now.isoformat(sep=" "),
            return_mileage=return_mileage,
            miles_driven=return_mileage - start,
            late_return=now > due
        )

        # Update mileage and check waiting list
        vehicle["mileage"] = return_mileage
        self.notify_waiting_members()

        # Calculate mileage and late return charges
        try:
            from pricing import calcMileageCharge, calcLateFee

            category = vehicle.get("category")

            mileage = calcMileageCharge(
                category, start, return_mileage
            )

            late = calcLateFee(category, due, now)

        except (ImportError, ValueError) as error:
            booking.update(
                billing_status="pending",
                billing_error=str(error)
            )

        else:
            booking.update(
                mileage_charge=mileage["mileageCharge"],
                late_fee=late["feeAmt"],
                billing_status="calculated"
            )

        return booking_id