STATUSES = ("available", "booked", "in_maintenance", "out_of_service", "retired")


def change_status(current_status, new_status, inspection_done):
    """VF3: Is this change of vehicle status allowed?"""
    current = str(current_status).strip().lower().replace(" ", "_")
    new = str(new_status).strip().lower().replace(" ", "_")

    if current not in STATUSES or new not in STATUSES:
        return {"result": "invalid", "reason": "Status is not one of the known statuses."}

    if current == new:
        return {"result": "rejected", "reason": "Vehicle already has that status."}

    if current == "retired":
        return {"result": "rejected", "reason": "A retired vehicle cannot change status."}

    if current == "in_maintenance" and new not in ("available", "out_of_service"):
        return {"result": "rejected",
                "reason": "In maintenance can only go to available or out of service."}

    if current == "booked" and new == "in_maintenance":
        return {"result": "rejected",
                "reason": "A booked vehicle cannot go straight to in maintenance."}

    if current == "out_of_service" and new == "available":
        if inspection_done is not True:
            return {"result": "rejected",
                    "reason": "An inspection must be done before it becomes available."}

    return {"result": "allowed", "reason": "Status change is allowed.", "new_status": new}
