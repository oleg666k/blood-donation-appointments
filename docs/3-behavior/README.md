# Lab 3 — Behavior

## Sequence Diagram: Book Appointment

```mermaid
sequenceDiagram
    autonumber
    actor Donor
    participant UI as Web/Booking UI
    participant Service as AppointmentService
    participant DB as Database
    participant SMS as SMS Service

    Donor->>UI: Select donation type & view slots
    UI->>Service: getAvailableSlots(donationTypeId)
    Service->>DB: Query open slots & active appointments
    DB-->>Service: Slots & active counts
    Service-->>UI: Open slots (capacity > active)
    UI-->>Donor: Display available slots

    Donor->>UI: Choose slot & submit booking
    UI->>Service: bookAppointment(donorId, slotId)
    Service->>DB: Check active appointment for donorId & lock slot

    alt 4a. Donor already has active appointment
        DB-->>Service: Active appointment exists
        Service-->>UI: Reject booking (active appointment exists)
        UI-->>Donor: Show existing active appointment
    else 4b. Slot has no available capacity left
        DB-->>Service: Slot full (active >= capacity)
        Service-->>UI: Reject booking (slot full)
        UI-->>Donor: Inform donor slot is full
    else Slot available & no active appointment
        Service->>DB: Insert Appointment (status = Booked)
        DB-->>Service: Appointment saved (id, Booked)
        Service->>SMS: Send booking confirmation(donorId, appointmentId)
        alt 6a. SMS Service unavailable / timeout
            SMS-->>Service: Timeout / error
            Service->>DB: Queue SMS retry for appointmentId
        else SMS delivered
            SMS-->>Service: Sent OK
        end
        Service-->>UI: Booking confirmed (status = Booked)
        UI-->>Donor: Show appointment details & Booked status
    end
