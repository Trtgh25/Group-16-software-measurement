SORTS = ("seats", "price", "mileage")


def search_fleet(fleet, vehicle_type=None, min_seats=None, fuel=None, only_available=False, sort_by=None):
    """VF7: Find vehicles that match the filters, with an optional sort."""
    if type(fleet) is not list:
        return {"result": "invalid", "reason": "Fleet must be a list of vehicles.", "vehicles": []}

    if min_seats is not None and (type(min_seats) is not int or min_seats < 1):
        return {"result": "invalid", "reason": "Minimum seats must be at least 1.", "vehicles": []}

    sortTidy = str(sort_by).strip().lower()

    if sort_by is not None and sortTidy not in SORTS:
        return {"result": "invalid", "reason": "Sort must be seats, price or mileage.", "vehicles": []}

    typeTidy = str(vehicle_type).strip().lower()
    fuelTidy = str(fuel).strip().lower()
    matches = []

    for vehicle in fleet:
        if vehicle_type is not None and vehicle["type"] != typeTidy:
            continue
        if min_seats is not None and vehicle["seats"] < min_seats:
            continue
        if fuel is not None and vehicle["fuel"] != fuelTidy:
            continue
        if only_available and vehicle["status"] != "available":
            continue
        matches.append(vehicle)

    if sort_by is not None:
        matches = sorted(matches, key=lambda vehicle: vehicle[sortTidy])

    if not matches:
        return {"result": "none", "reason": "No vehicles found.", "vehicles": []}

    return {"result": "found", "reason": str(len(matches)) + " vehicle(s) found.", "vehicles": matches}
