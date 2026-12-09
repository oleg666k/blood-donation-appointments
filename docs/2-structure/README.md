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
```

### Class Responsibilities

| Class | Responsibility |
| --- | --- |
| `Donor` | Represents a blood donor who browses open slots and books or cancels an appointment. |
| `Nurse` | Represents medical staff managing donation slots and recording visit outcomes. |
| `DonationType` | Defines a type of blood donation (e.g., whole blood, plasma) and its standard duration. |
| `DonationSlot` | Represents a scheduled time window at a center location with a fixed donor capacity. |
| `Appointment` | Represents a donor's reservation for a specific slot and tracks its lifecycle state. |
| `AppointmentStatus` | Enumerates the valid lifecycle states of an appointment (`Booked`, `Confirmed`, `Completed`, `Cancelled`, `NoShow`). |

## Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    DONORS ||--o{ APPOINTMENTS : places
    DONATION_SLOTS ||--o{ APPOINTMENTS : receives
    DONATION_TYPES ||--o{ DONATION_SLOTS : categorizes
    NURSES ||--o{ DONATION_SLOTS : manages

    DONORS {
        uuid id PK
        varchar full_name
        varchar phone_number UK
        varchar blood_group
    }

    NURSES {
        uuid id PK
        varchar full_name
        varchar license_number UK
    }

    DONATION_TYPES {
        uuid id PK
        varchar name UK
        int duration_minutes
    }

    DONATION_SLOTS {
        uuid id PK
        uuid donation_type_id FK
        uuid managed_by_nurse_id FK
        timestamp start_at
        timestamp end_at
        int capacity
        varchar location
    }

    APPOINTMENTS {
        uuid id PK
        uuid donor_id FK
        uuid slot_id FK
        varchar status
        timestamp booked_at
        text notes
    }
```

## Mapping Between Class Diagram and ERD

| Class Diagram Element | ERD Element | Mapping Notes |
| --- | --- | --- |
| `Donor` (`id`, `fullName`, `phoneNumber`, `bloodGroup`) | `DONORS` (`id`, `full_name`, `phone_number`, `blood_group`) | Entity maps 1-to-1 to a table; camelCase attributes become snake_case columns; `phone_number` has a `UK` constraint. |
| `Nurse` (`id`, `fullName`, `licenseNumber`) | `NURSES` (`id`, `full_name`, `license_number`) | Entity maps 1-to-1 to a table; `license_number` is unique (`UK`). |
| `DonationType` (`id`, `name`, `durationMinutes`) | `DONATION_TYPES` (`id`, `name`, `duration_minutes`) | Lookup entity mapped to a table with unique `name`. |
| `DonationSlot` (`id`, `startAt`, `endAt`, `capacity`, `location`) | `DONATION_SLOTS` (`id`, `start_at`, `end_at`, `capacity`, `location`) | Entity maps to a table; derived operation `availableSpots()` is omitted from columns because it is calculated at runtime. |
| `Appointment` (`id`, `status`, `bookedAt`, `notes`) | `APPOINTMENTS` (`id`, `status`, `booked_at`, `notes`) | Entity maps to a table; behavioral methods (`confirm()`, `cancel()`, etc.) live in application code, not in the database schema. |
| `AppointmentStatus` (`<<enumeration>>`) | `APPOINTMENTS.status` (`varchar`) | Enumeration is stored as a constrained string column (`Booked`, `Confirmed`, `Completed`, `Cancelled`, `NoShow`) rather than a separate table. |
| Association `Donor 1 -- 0..* Appointment` | `APPOINTMENTS.donor_id` (`FK` -> `DONORS.id`) | One-to-many association is realized by placing a foreign key on the many (`APPOINTMENTS`) side. |
| Association `DonationSlot 1 -- 0..* Appointment` | `APPOINTMENTS.slot_id` (`FK` -> `DONATION_SLOTS.id`) | One-to-many association is realized via `slot_id` foreign key in `APPOINTMENTS`. |
| Association `DonationType 1 -- 0..* DonationSlot` | `DONATION_SLOTS.donation_type_id` (`FK` -> `DONATION_TYPES.id`) | One-to-many association is realized via `donation_type_id` foreign key in `DONATION_SLOTS`. |
| Association `Nurse 1 -- 0..* DonationSlot` | `DONATION_SLOTS.managed_by_nurse_id` (`FK` -> `NURSES.id`) | One-to-many association is realized via `managed_by_nurse_id` foreign key in `DONATION_SLOTS`. |

## Business Rules Not Enforced by the Relational Schema

Foreign keys (`PK`/`FK`) and basic unique constraints (`UK`) guarantee referential integrity, but they cannot enforce state-dependent or aggregate invariants:

1. **Single active appointment per donor (BR-2):** A donor can have many historical rows in `APPOINTMENTS` (`Completed`, `Cancelled`, `NoShow`), so a simple `UNIQUE (donor_id)` constraint is impossible. Preventing a donor from holding two simultaneous `Booked` or `Confirmed` appointments requires application-level validation (or a partial unique index `WHERE status IN ('Booked', 'Confirmed')`).
2. **Slot capacity limit (BR-1 & BR-3):** Foreign keys allow any number of `APPOINTMENTS` rows to reference the same `slot_id`. Ensuring that the count of `Booked` and `Confirmed` appointments for a slot never exceeds `DONATION_SLOTS.capacity` must be enforced in domain/service logic inside a transaction.
