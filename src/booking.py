from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Protocol
from uuid import uuid4


class AppointmentStatus(str, Enum):
    BOOKED = "Booked"
    CONFIRMED = "Confirmed"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"
    NO_SHOW = "NoShow"


class SmsGateway(Protocol):
    def send_sms(self, phone_number: str, message: str) -> bool:
        ...


@dataclass
class Donor:
    id: str
    full_name: str
    phone_number: str
    blood_group: str
    eligible: bool = True


@dataclass
class DonationSlot:
    id: str
    donation_type_id: str
    start_at: datetime
    end_at: datetime
    capacity: int
    location: str

    def __post_init__(self) -> None:
        if self.capacity < 1:
            raise ValueError("Slot capacity must be at least 1")


@dataclass
class Appointment:
    id: str
    donor_id: str
    slot_id: str
    status: AppointmentStatus = AppointmentStatus.BOOKED
    booked_at: datetime = field(default_factory=datetime.utcnow)
    notes: str = ""

    def is_active(self) -> bool:
        return self.status in (AppointmentStatus.BOOKED, AppointmentStatus.CONFIRMED)

    def confirm(self, available_spots: int) -> None:
        if self.status != AppointmentStatus.BOOKED:
            raise ValueError(f"Cannot confirm appointment in status {self.status}")
        if available_spots <= 0:
            raise ValueError("No available capacity left in slot")
        self.status = AppointmentStatus.CONFIRMED

    def cancel(self, current_time: datetime, slot_start_at: datetime) -> None:
        if not self.is_active():
            raise ValueError(f"Cannot cancel appointment in status {self.status}")
        if current_time >= slot_start_at:
            raise ValueError("Cannot cancel appointment after slot start time")
        self.status = AppointmentStatus.CANCELLED

    def complete(self) -> None:
        if self.status != AppointmentStatus.CONFIRMED:
            raise ValueError(f"Cannot complete appointment unless Confirmed (current: {self.status})")
        self.status = AppointmentStatus.COMPLETED

    def mark_no_show(self, current_time: datetime, slot_end_at: datetime) -> None:
        if not self.is_active():
            raise ValueError(f"Cannot mark no-show for appointment in status {self.status}")
        if current_time < slot_end_at:
            raise ValueError("Cannot mark no-show before slot window ends")
        self.status = AppointmentStatus.NO_SHOW


@dataclass
class BookingResult:
    success: bool
    appointment: Optional[Appointment] = None
    sms_sent: bool = False
    sms_queued_for_retry: bool = False
    error_code: Optional[str] = None
    message: str = ""


class AppointmentService:
    def __init__(self, sms_gateway: SmsGateway) -> None:
        self.sms_gateway = sms_gateway
        self.donors: Dict[str, Donor] = {}
        self.slots: Dict[str, DonationSlot] = {}
        self.appointments: Dict[str, Appointment] = {}
        self.sms_retry_queue: List[Dict[str, str]] = []

    def register_donor(self, donor: Donor) -> None:
        self.donors[donor.id] = donor

    def add_slot(self, slot: DonationSlot) -> None:
        self.slots[slot.id] = slot

    def active_count_for_slot(self, slot_id: str) -> int:
        return sum(
            1
            for appt in self.appointments.values()
            if appt.slot_id == slot_id and appt.is_active()
        )

    def available_spots(self, slot_id: str) -> int:
        slot = self.slots[slot_id]
        return max(0, slot.capacity - self.active_count_for_slot(slot_id))

    def get_open_slots(self, donation_type_id: Optional[str] = None) -> List[DonationSlot]:
        result: List[DonationSlot] = []
        for slot in self.slots.values():
            if donation_type_id is not None and slot.donation_type_id != donation_type_id:
                continue
            if self.available_spots(slot.id) > 0:
                result.append(slot)
        return result

    def has_active_appointment(self, donor_id: str) -> Optional[Appointment]:
        for appt in self.appointments.values():
            if appt.donor_id == donor_id and appt.is_active():
                return appt
        return None

    def book_appointment(self, donor_id: str, slot_id: str, booked_at: Optional[datetime] = None) -> BookingResult:
        donor = self.donors.get(donor_id)
        if donor is None or not donor.eligible:
            return BookingResult(
                success=False,
                error_code="INELIGIBLE_DONOR",
                message="Donor is not eligible or not found.",
            )

        slot = self.slots.get(slot_id)
        if slot is None:
            return BookingResult(
                success=False,
                error_code="SLOT_NOT_FOUND",
                message="Donation slot not found.",
            )

        # Extension 4a
        existing_active = self.has_active_appointment(donor_id)
        if existing_active is not None:
            return BookingResult(
                success=False,
                appointment=existing_active,
                error_code="ACTIVE_APPOINTMENT_EXISTS",
                message="Donor already has an active appointment.",
            )

        # Extension 4b
        if self.available_spots(slot_id) <= 0:
            return BookingResult(
                success=False,
                error_code="SLOT_FULL",
                message="Chosen slot has no available capacity left.",
            )

        # Step 5
        appointment = Appointment(
            id=str(uuid4()),
            donor_id=donor_id,
            slot_id=slot_id,
            status=AppointmentStatus.BOOKED,
            booked_at=booked_at or datetime.utcnow(),
        )
        self.appointments[appointment.id] = appointment

        # Step 6 
        sms_text = (
            f"Appointment {appointment.id} booked for slot {slot.id} "
            f"at {slot.start_at.isoformat()} ({slot.location})."
        )
        try:
            sent = self.sms_gateway.send_sms(donor.phone_number, sms_text)
        except Exception:
            sent = False

        if sent:
            return BookingResult(
                success=True,
                appointment=appointment,
                sms_sent=True,
                sms_queued_for_retry=False,
                message="Appointment booked and SMS confirmation sent.",
            )

        self.sms_retry_queue.append(
            {
                "appointment_id": appointment.id,
                "phone_number": donor.phone_number,
                "message": sms_text,
            }
        )
        return BookingResult(
            success=True,
            appointment=appointment,
            sms_sent=False,
            sms_queued_for_retry=True,
            message="Appointment booked; SMS queued for later retry.",
        )

    def confirm_appointment(self, appointment_id: str) -> Appointment:
        appt = self.appointments[appointment_id]
        active_others = sum(
            1
            for item in self.appointments.values()
            if item.id != appt.id and item.slot_id == appt.slot_id and item.is_active()
        )
        slot = self.slots[appt.slot_id]
        spots_for_confirm = max(0, slot.capacity - active_others)
        appt.confirm(spots_for_confirm)
        return appt

    def cancel_appointment(self, appointment_id: str, current_time: datetime) -> Appointment:
        appt = self.appointments[appointment_id]
        slot = self.slots[appt.slot_id]
        appt.cancel(current_time=current_time, slot_start_at=slot.start_at)
        return appt

    def complete_appointment(self, appointment_id: str) -> Appointment:
        appt = self.appointments[appointment_id]
        appt.complete()
        return appt

    def mark_no_show(self, appointment_id: str, current_time: datetime) -> Appointment:
        appt = self.appointments[appointment_id]
        slot = self.slots[appt.slot_id]
        appt.mark_no_show(current_time=current_time, slot_end_at=slot.end_at)
        return appt