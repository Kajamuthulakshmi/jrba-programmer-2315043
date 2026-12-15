"""Object-oriented parcel, pricing, status tracking, and hub models for VPS."""

import math
import re

_PARCEL_ID_PATTERN = re.compile(r"VPS[0-9]{4}")


class InvalidStatusError(Exception):
    """Raised when an invalid parcel status transition is requested."""


class Parcel:
    """Base parcel class with validation, billable weight, and status history."""

    service = "parcel"
    _NEXT_STATUS = {
        "BOOKED": "IN_TRANSIT",
        "IN_TRANSIT": "OUT_FOR_DELIVERY",
        "OUT_FOR_DELIVERY": "DELIVERED",
    }
    _RETURNABLE_STATUSES = {"IN_TRANSIT", "OUT_FOR_DELIVERY"}

    # AI-assisted (Gemini), checked by me
    def __init__(self, parcel_id, sender, destination, weight_kg):
        if not isinstance(parcel_id, str) or not _PARCEL_ID_PATTERN.fullmatch(parcel_id):
            raise ValueError(f"Invalid parcel id: {parcel_id!r} (expected 'VPS' followed by 4 digits)")
        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Sender cannot be empty")
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Destination cannot be empty")
        if (
            isinstance(weight_kg, bool)
            or not isinstance(weight_kg, (int, float))
            or math.isnan(weight_kg)
            or math.isinf(weight_kg)
        ):
            raise ValueError(f"Invalid weight_kg: {weight_kg!r} (must be a number)")
        if weight_kg <= 0 or weight_kg > 30:
            raise ValueError(f"Weight must be > 0 and <= 30 kg, got {weight_kg}")

        self.parcel_id = parcel_id
        self.sender = sender.strip()
        self.destination = destination.strip()
        self.weight_kg = weight_kg
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Return the weight rounded up to the next whole kg (minimum 1 kg)."""
        return max(1, math.ceil(self.weight_kg))

    def charge(self):
        """Return the shipping charge in rupees; overridden by subclasses."""
        raise NotImplementedError("Subclasses must implement charge()")

    def advance(self):
        """Move the parcel to the next delivery stage or raise InvalidStatusError."""
        next_status = self._NEXT_STATUS.get(self.status)
        if next_status is None:
            raise InvalidStatusError(f"Cannot advance parcel from status {self.status}")
        self.status = next_status
        self.history.append(self.status)
        return self.status

    def mark_returned(self):
        """Mark an in-transit or out-for-delivery parcel as RETURNED."""
        if self.status not in self._RETURNABLE_STATUSES:
            raise InvalidStatusError(f"Cannot mark parcel returned from status {self.status}")
        self.status = "RETURNED"
        self.history.append(self.status)
        return self.status

    def to_dict(self):
        """Return a JSON-serializable dictionary summary of the parcel."""
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,
            "charge": self.charge(),
        }

    def __repr__(self):
        return f"{type(self).__name__}({self.parcel_id!r}, {self.destination!r}, {self.weight_kg} kg, {self.status})"


class StandardParcel(Parcel):
    """Standard parcel: Rs 40 base + Rs 20 per billable kg."""

    service = "standard"

    def charge(self):
        return 40 + 20 * self.billable_kg()


class ExpressParcel(Parcel):
    """Express parcel: Rs 60 base + Rs 30 per billable kg."""

    service = "express"

    def charge(self):
        return 60 + 30 * self.billable_kg()


class FragileParcel(StandardParcel):
    """Fragile parcel: standard charge plus Rs 25 handling fee."""

    service = "fragile"

    def charge(self):
        return super().charge() + 25


_SERVICE_CLASSES = {
    "standard": StandardParcel,
    "express": ExpressParcel,
    "fragile": FragileParcel,
}


def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Create the appropriate Parcel subclass for the given service name."""
    key = service.strip().lower() if isinstance(service, str) else ""
    parcel_cls = _SERVICE_CLASSES.get(key)
    if parcel_cls is None:
        raise ValueError(f"Unknown service: {service}")
    return parcel_cls(parcel_id, sender, destination, weight_kg)


class Hub:
    """Courier hub managing parcels indexed by parcel_id."""

    def __init__(self, name):
        self.name = name
        self._parcels = {}

    def add(self, parcel):
        """Add a parcel to the hub or raise ValueError if parcel_id already exists."""
        if parcel.parcel_id in self._parcels:
            raise ValueError(f"Duplicate parcel id: {parcel.parcel_id}")
        self._parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        """Return the parcel with parcel_id, or None if not found."""
        return self._parcels.get(parcel_id)

    def parcels_for(self, destination):
        """Return parcels matching destination in the order they were added."""
        target = destination.strip() if isinstance(destination, str) else destination
        return [p for p in self._parcels.values() if p.destination == target]

    def count_by_status(self):
        """Return a dictionary mapping each present status to its parcel count."""
        counts = {}
        for parcel in self._parcels.values():
            counts[parcel.status] = counts.get(parcel.status, 0) + 1
        return counts

    def total_revenue(self):
        """Return total charges for all parcels except RETURNED ones."""
        return sum(p.charge() for p in self._parcels.values() if p.status != "RETURNED")

    def __len__(self):
        return len(self._parcels)

    def __iter__(self):
        return iter(self._parcels.values())
