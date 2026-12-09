import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.booking import (
    AppointmentService,
    AppointmentStatus,
    DonationSlot,
    Donor,
)


class FakeSmsGateway:
    def __init__(self, should_fail: bool = False) -> None:
        self.should_fail = should_fail
        self.sent_messages = []

    def send_sms(self, phone_number: str, message: str) -> bool:
        if self.should_fail:
            raise RuntimeError("SMS gateway timeout")
        self.sent_messages.append((phone_number, message))
        return True


class BloodDonationBookingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.now = datetime(2026, 12, 10, 9, 0)
        self.slot1 = DonationSlot(
            id="slot-1",
            donation_type_id="whole-blood",
            start_at=self.now + timedelta(hours=4),
            end_at=self.now + timedelta(hours=5),
            capacity=1,
            location="Main Center",
        )
        self.slot2 = DonationSlot(
            id="slot-2",
            donation_type_id="plasma",
            start_at=self.now + timedelta(days=1),
            end_at=self.now + timedelta(days=1, hours=1),
            capacity=2,
            location="North Point",
        )
        self.donor1 = Donor(
            id="donor-1",
            full_name="Oleg Donor",
            phone_number="+380501112233",
            blood_group="A+",
        )
        self.donor2 = Donor(
            id="donor-2",
            full_name="Anna Donor",
            phone_number="+380504445566",
            blood_group="O+",
        )

    def test_main_success_scenario_books_and_sends_sms(self) -> None:
        sms = FakeSmsGateway(should_fail=False)
        service = AppointmentService(sms_gateway=sms)
        service.register_donor(self.donor1)
        service.add_slot(self.slot1)

        open_slots = service.get_open_slots("whole-blood")
        self.assertEqual([s.id for s in open_slots], ["slot-1"])

        result = service.book_appointment("donor-1", "slot-1", booked_at=self.now)
        self.assertTrue(result.success)
        self.assertIsNotNone(result.appointment)
        self.assertEqual(result.appointment.status, AppointmentStatus.BOOKED)
        self.assertTrue(result.sms_sent)
        self.assertFalse(result.sms_queued_for_retry)
        self.assertEqual(len(sms.sent_messages), 1)
        self.assertEqual(service.available_spots("slot-1"), 0)

    def test_extension_4a_rejects_second_active_appointment(self) -> None:
        sms = FakeSmsGateway()
        service = AppointmentService(sms_gateway=sms)
        service.register_donor(self.donor1)
        service.add_slot(self.slot1)
        service.add_slot(self.slot2)

        first = service.book_appointment("donor-1", "slot-1", booked_at=self.now)
        self.assertTrue(first.success)

        second = service.book_appointment("donor-1", "slot-2", booked_at=self.now)
        self.assertFalse(second.success)
        self.assertEqual(second.error_code, "ACTIVE_APPOINTMENT_EXISTS")
        self.assertEqual(second.appointment.id, first.appointment.id)

    def test_extension_4b_rejects_when_slot_is_full(self) -> None:
        sms = FakeSmsGateway()
        service = AppointmentService(sms_gateway=sms)
        service.register_donor(self.donor1)
        service.register_donor(self.donor2)
        service.add_slot(self.slot1)

        first = service.book_appointment("donor-1", "slot-1", booked_at=self.now)
        self.assertTrue(first.success)

        second = service.book_appointment("donor-2", "slot-1", booked_at=self.now)
        self.assertFalse(second.success)
        self.assertEqual(second.error_code, "SLOT_FULL")

    def test_extension_6a_keeps_booked_and_queues_retry_when_sms_fails(self) -> None:
        sms = FakeSmsGateway(should_fail=True)
        service = AppointmentService(sms_gateway=sms)
        service.register_donor(self.donor1)
        service.add_slot(self.slot1)

        result = service.book_appointment("donor-1", "slot-1", booked_at=self.now)
        self.assertTrue(result.success)
        self.assertEqual(result.appointment.status, AppointmentStatus.BOOKED)
        self.assertFalse(result.sms_sent)
        self.assertTrue(result.sms_queued_for_retry)
        self.assertEqual(len(service.sms_retry_queue), 1)

    def test_lifecycle_transitions_and_cancellation_frees_spot(self) -> None:
        sms = FakeSmsGateway()
        service = AppointmentService(sms_gateway=sms)
        service.register_donor(self.donor1)
        service.register_donor(self.donor2)
        service.add_slot(self.slot2)

        appt1 = service.book_appointment("donor-1", "slot-2", booked_at=self.now).appointment
        self.assertEqual(service.available_spots("slot-2"), 1)

        service.confirm_appointment(appt1.id)
        self.assertEqual(appt1.status, AppointmentStatus.CONFIRMED)

        service.complete_appointment(appt1.id)
        self.assertEqual(appt1.status, AppointmentStatus.COMPLETED)
        # appt1 is no longer active, so both spots in slot-2 are open again
        self.assertEqual(service.available_spots("slot-2"), 2)

        # Booking and cancelling before slot start frees the spot back to 2
        appt2 = service.book_appointment("donor-2", "slot-2", booked_at=self.now).appointment
        self.assertEqual(service.available_spots("slot-2"), 1)

        service.cancel_appointment(appt2.id, current_time=self.now + timedelta(hours=1))
        self.assertEqual(appt2.status, AppointmentStatus.CANCELLED)
        self.assertEqual(service.available_spots("slot-2"), 2)

    def test_no_show_transition_after_slot_window(self) -> None:
        sms = FakeSmsGateway()
        service = AppointmentService(sms_gateway=sms)
        service.register_donor(self.donor1)
        service.add_slot(self.slot1)

        appt = service.book_appointment("donor-1", "slot-1", booked_at=self.now).appointment
        with self.assertRaises(ValueError):
            service.mark_no_show(appt.id, current_time=self.slot1.start_at)

        service.mark_no_show(appt.id, current_time=self.slot1.end_at)
        self.assertEqual(appt.status, AppointmentStatus.NO_SHOW)


if __name__ == "__main__":
    unittest.main()