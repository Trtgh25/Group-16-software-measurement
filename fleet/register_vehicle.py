def _compact(plate):
    """Plate with no spaces and in capitals, so 'ab12 cde' and 'AB12CDE' match."""
    return plate.replace(" ", "").upper()


def register_vehicle(plate, vin, year, seats, vehicle_type, fuel, existing_plates, current_year):
    """VF1: Can this new vehicle be added to the fleet?"""
    if not isinstance(plate, str) or not plate.strip():
        return {"result": "invalid", "reason": "Plate number is required."}

    if not isinstance(vin, str) or not vin.strip():
        return {"result": "invalid", "reason": "VIN is required."}

    if (not isinstance(existing_plates, (list, tuple, set))
            or any(not isinstance(old, str) for old in existing_plates)):
        return {"result": "invalid", "reason": "Existing plates must be a list of text."}

    if isinstance(current_year, bool) or not isinstance(current_year, int):
        return {"result": "invalid", "reason": "Current year must be a whole number."}

    plate = plate.strip().upper()

    if _compact(plate) in [_compact(old) for old in existing_plates]:
        return {"result": "rejected", "reason": "Plate number already exists."}

    if len(vin.strip()) != 17:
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
