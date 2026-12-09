# Lab 2 — Structure

## Domain Class Diagram

```mermaid
classDiagram
    class Donor {
        +UUID id
        +String fullName
        +String phoneNumber
        +String bloodGroup
    }

    class Nurse {
        +UUID id
        +String fullName
        +String licenseNumber
    }

    class DonationType {
        +UUID id
        +String name
        +int durationMinutes
    }

    class DonationSlot {
        +UUID id
        +DateTime startAt
        +DateTime endAt
        +int capacity
        +String location
        +availableSpots() int
    }

    class Appointment {
        +UUID id
        +AppointmentStatus status
        +DateTime bookedAt
        +String notes
        +confirm() void
        +cancel() void
        +complete() void
        +markNoShow() void
    }

    class AppointmentStatus {
        <<enumeration>>
        Booked
        Confirmed
        Completed
        Cancelled
        NoShow
    }

    Donor "1" -- "0..*" Appointment : books
    DonationSlot "1" -- "0..*" Appointment : scheduled in
    DonationType "1" -- "0..*" DonationSlot : defines type for
    Nurse "1" -- "0..*" DonationSlot : manages
    Appointment --> AppointmentStatus : status
