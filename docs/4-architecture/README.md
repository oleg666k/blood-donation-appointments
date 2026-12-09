# Lab 4 — Architecture

## System Context Diagram (C4 Level 1)

![System Context Diagram](context.svg)

## Container Diagram (C4 Level 2)

![Container Diagram](containers.svg)

Source model: [workspace.dsl](workspace.dsl)

## Containers

| Container | Responsibility | Technology / Type |
| --- | --- | --- |
| `Web Booking App` | Presents open slots to donors, submits bookings/cancellations, and provides nurse views for slots and outcomes. | Web UI |
| `Booking API` | Validates business rules (`BR-1` to `BR-4`), manages appointment status transitions, and triggers SMS notifications. | Application Service |
| `Relational Database` | Persists `Donors`, `Nurses`, `DonationTypes`, `DonationSlots`, and `Appointments` with relational constraints. | Database |

## Architecture Decision Record (ADR)

### ADR-001: Keep slot capacity and active-appointment checks in `Booking API` inside a transactional write

* **Status:** Accepted
* **Context:** Concurrent booking requests or confirmation actions could reserve more appointments than a slot's `capacity` (`BR-1`, `BR-3`), or allow a donor to create more than one active (`Booked`/`Confirmed`) appointment (`BR-2`). Relying only on read-then-write checks without atomic validation risks race conditions (`F2` from Lab 3).
* **Decision:** Perform donor active-appointment validation, slot availability validation, and `Appointment` creation (`Booked`) together inside a single transactional operation in `Booking API`, and queue SMS retries on `SMS Service` failure (`6a`) rather than rolling back a valid booking.
* **Consequences:** Booking and status transitions stay consistent under concurrent requests, while `SMS Service` outages do not lose valid bookings; this adds transaction/locking logic in the application service and requires a retry queue for failed SMS deliveries.
