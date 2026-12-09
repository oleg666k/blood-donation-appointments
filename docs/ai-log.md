# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.


## Lab 1

* **Asked:**  Advice on how to structure the system description, use case diagram, and specification for Blood donation appointments (specifically focusing on Book Appointment as the main use case)
* **Accepted:** Structured main use case around `Book Appointment` with explicit checks in step 4 and extensions `3a`, `4a`, `4b`, `6a`, and kept `SMS Service` as a supporting actor on the right.
* **Rejected:** Excluded login/registration use cases and low-level UI form steps so use cases remain pure user goals.
## Lab 2

* **Asked:** Advice on designing the domain class diagram, relational ERD, class-to-table mapping table, and identifying schema-unenforced business rules for Blood donation appointments.
* **Accepted:** Recommended keeping pure domain classes (Donor, Nurse, DonationType, DonationSlot, Appointment, AppointmentStatus), mapping the AppointmentStatus enum to a varchar column in APPOINTMENTS, and highlighting BR-1/BR-2 as invariants requiring service-layer checks.
* **Rejected:** Advised against including UI screens, controllers, and repository classes in the domain model so it stays focused on business concepts.

## Lab 3

* **Asked:** Advice on designing a sequence diagram with alt branches for Book Appointment, a state diagram for Appointment, traceability and state tables, and identifying behavioral findings (F1, F2).
* **Accepted:** Recommended modeling 4a, 4b, and 6a as explicit alt branches in Mermaid sequenceDiagram, keeping Booked, Confirmed, Completed, Cancelled, and NoShow aligned with Lab 2, and documenting concurrency/lifecycle findings.
* **Rejected:** • Advised against cluttering the sequence diagram with authentication or low-level UI rendering steps.
