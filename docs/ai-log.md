# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.

## Lab 1 — TODO: date

## Lab 1

* **Asked:**  Advice on how to structure the system description, use case diagram, and specification for Blood donation appointments (specifically focusing on Book Appointment as the main use case)
* **Accepted:** Structured main use case around `Book Appointment` with explicit checks in step 4 and extensions `3a`, `4a`, `4b`, `6a`, and kept `SMS Service` as a supporting actor on the right.
* **Rejected:** Excluded login/registration use cases and low-level UI form steps so use cases remain pure user goals.
## Lab 2

* **Asked:** Advice on designing the domain class diagram, relational ERD, class-to-table mapping table, and identifying schema-unenforced business rules for Blood donation appointments.
* **Accepted:** Recommended keeping pure domain classes (Donor, Nurse, DonationType, DonationSlot, Appointment, AppointmentStatus), mapping the AppointmentStatus enum to a varchar column in APPOINTMENTS, and highlighting BR-1/BR-2 as invariants requiring service-layer checks.
* **Rejected:** Advised against including UI screens, controllers, and repository classes in the domain model so it stays focused on business concepts.
