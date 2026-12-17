def register_vehicle(plate, vin, year, seats, vehicle_type, fuel, existing_plates, current_year):
    """VF1: Can this new vehicle be added to the fleet?"""
    if not isinstance(plate, str) or not plate.strip():
        return {"result": "rejected", "reason": "Plate number is required."}

    plate = plate.strip().upper()

    if plate in existing_plates:
        return {"result": "rejected", "reason": "Plate number already exists."}

    if not isinstance(vin, str) or len(vin.strip()) != 17:
        return {"result": "rejected", "reason": "VIN must be exactly 17 characters."}

    if isinstance(year, bool) or not isinstance(year, int):
        return {"result": "invalid", "reason": "Year must be a whole number."}

    if year < 1990 or year > current_year:
        return {"result": "rejected", "reason": "Year must be between 1990 and this year."}

    if isinstance(seats, bool) or not isinstance(seats, int):
        return {"result": "invalid", "reason": "Seats must be a whole number."}

    if seats < 1 or seats > 9:
        return {"result": "rejected", "reason": "Seats must be between 1 and 9."}

    vehicle_type = str(vehicle_type).strip().lower()

    if vehicle_type not in ("car", "van", "minibus"):
        return {"result": "rejected", "reason": "Type must be car, van or minibus."}

    fuel = str(fuel).strip().lower()

    if fuel not in ("petrol", "diesel", "electric", "hybrid"):
        return {"result": "rejected", "reason": "Fuel must be petrol, diesel, electric or hybrid."}

    return {"result": "registered", "reason": "Vehicle can be added.",
            "plate": plate, "vehicle_type": vehicle_type, "fuel": fuel}
