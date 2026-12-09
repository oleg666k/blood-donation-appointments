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
```

### Traceability to Use Case Specification (`Book Appointment`)

| Use Case Step / Extension | Sequence Diagram Flow / Block | Notes |
| --- | --- | --- |
| Step 1–2 (Select type, show open slots) | Messages 1–6 (`getAvailableSlots`) | Returns only slots with available capacity (`capacity - active > 0`). |
| Step 3–4 (Submit booking, check donor & slot) | Messages 7–9 (`bookAppointment`, active & slot check) | Validates `BR-1` and `BR-2` before creating a `Booked` record. |
| Extension `3a` (No open slots match) | Covered in `getAvailableSlots` response | Empty open-slot list prompts donor to pick another type/filter. |
| Extension `4a` (Donor already has active appointment) | `alt [4a. Donor already has active appointment]` | Blocks duplicate active `Booked`/`Confirmed` appointment (`BR-2`). |
| Extension `4b` (Chosen slot is full) | `alt [4b. Slot has no available capacity left]` | Prevents overbooking when capacity is reached (`BR-1`). |
| Step 5–7 (Save `Booked`, send SMS, show result) | `else [Slot available...]` + messages after `Insert Appointment` | Persists `Appointment` in `Booked` status and returns confirmation. |
| Extension `6a` (SMS Service unavailable / timeout) | `alt [6a. SMS Service unavailable / timeout]` | Keeps `Booked` appointment intact and schedules retry instead of failing booking. |

## State Diagram: Appointment Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Booked : bookAppointment()

    Booked --> Confirmed : confirmSlot() [availableSpots > 0]
    Booked --> Cancelled : cancel() [before slot startAt]
    Booked --> NoShow : markNoShow() [slot elapsed, donor absent]

    Confirmed --> Completed : complete() [donation finished]
    Confirmed --> Cancelled : cancel() [before slot startAt]
    Confirmed --> NoShow : markNoShow() [slot elapsed, donor absent]

    Completed --> [*]
    Cancelled --> [*]
    NoShow --> [*]
```

### States, Events, Guards, and Outcomes

| State / Transition | Event / Trigger | Guard / Condition | Resulting State / Effect |
| --- | --- | --- | --- |
| Initial → `Booked` | `bookAppointment()` | Donor has no active appointment and slot has capacity | Creates `Appointment` in `Booked`; SMS confirmation triggered |
| `Booked` → `Confirmed` | `confirmSlot()` | Slot still has available capacity (`BR-3`) | Moves appointment to `Confirmed` |
| `Booked` → `Cancelled` | `cancel()` | Current time is before slot `startAt` (`BR-4`) | Moves appointment to `Cancelled`; frees slot spot |
| `Confirmed` → `Cancelled` | `cancel()` | Current time is before slot `startAt` (`BR-4`) | Moves appointment to `Cancelled`; frees slot spot |
| `Confirmed` → `Completed` | `complete()` | Donation visit completed by nurse | Moves appointment to `Completed` (terminal) |
| `Booked` → `NoShow` | `markNoShow()` | Slot window passed without donor arrival | Moves appointment to `NoShow` (terminal) |
| `Confirmed` → `NoShow` | `markNoShow()` | Slot window passed without donor arrival | Moves appointment to `NoShow` (terminal) |

## Findings from Behavioral Modeling

* **F1 — Unspecified `Booked` → `Completed` shortcut in use case spec:** The Lab 1 use case focused on `Book Appointment`, whereas the state machine clarifies that a donor can also be marked `NoShow` from `Booked` or `Confirmed` if they miss the appointment window, while `Completed` normally follows `Confirmed`.
* **F2 — Race condition between capacity check and `Booked` creation:** In the sequence diagram, checking available capacity and inserting the `Booked` appointment are two separate interactions unless guarded by a transaction/lock on the slot; concurrent bookings could otherwise exceed `capacity` (`BR-1`).
