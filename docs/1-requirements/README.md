# Lab 1 — Requirements

## Use Case Diagram

![Use Case Diagram](use-case-diagram.svg)

Source: [use-case-diagram.puml](use-case-diagram.puml)

## Actors

| Actor | Kind | What they want from the system |
| --- | --- | --- |
| Donor | primary, a person | find an open donation slot and reserve an appointment |
| Nurse | primary, a person | maintain donation slots and record visit outcomes |
| SMS Service | supporting, an external system | delivers booking confirmations, cancellations, and reminders |

## Use Case Specification: Book Appointment

| Field | Content |
| --- | --- |
| **Primary actor** | Donor |
| **Level** | user goal |
| **Precondition** | The donor is signed in and meets basic eligibility profile requirements. |
| **Success guarantee** | An appointment in `Booked` status is stored for this donor and slot, and an SMS notification is queued/sent to the donor. |

### Main success scenario

1. Donor selects a donation type and views available slots.
2. System shows matching open slots with date, time window, location, and available capacity.
3. Donor chooses a slot and submits the appointment booking.
4. System checks that the donor has no other active appointment (`Booked` or `Confirmed`) and that the chosen slot still has available capacity.
5. System stores the appointment with status `Booked` and updates available slot capacity.
6. System requests SMS Service to send a booking confirmation to the donor.
7. System shows the donor the created appointment details and its `Booked` status.

### Extensions

* **3a. No open slots match the chosen criteria:** System informs the donor that no slots are available. The use case continues at step 1.
* **4a. Donor already has an active appointment (`Booked` or `Confirmed`):** System refuses the new booking and shows the existing active appointment. The use case ends.
* **4b. Chosen slot has no available capacity left:** System informs the donor that the slot is full. The use case continues at step 2.
* **6a. SMS Service is unavailable or times out:** System keeps the stored `Booked` appointment and schedules the SMS notification for later retry. The use case continues at step 7.

### Terms used above

* **Open slot** — a donation slot with at least one available place (`capacity - count(active appointments) > 0`).
* **Active appointment** — an appointment in `Booked` or `Confirmed` status.
