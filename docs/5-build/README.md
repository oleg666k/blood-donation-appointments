# Lab 5 — Build & Verification

## Vertical Slice Implemented

The vertical slice in `src/booking.py` implements the main `Book Appointment` flow and core `Appointment` lifecycle transitions from earlier labs[cite: 11, 35]:

* **Browse open slots & book (`get_open_slots`, `book_appointment`):** Filters slots with `available_spots > 0`, checks donor eligibility (`BR-2` active appointment check), checks slot capacity (`BR-1`), saves the `Appointment` in `Booked` status, and invokes `SmsGateway` (`6a` queues a retry entry if `SMS Service` fails instead of rolling back the booking)[cite: 11, 13, 33].
* **Lifecycle transitions (`confirm_appointment`, `cancel_appointment`, `complete_appointment`, `mark_no_show`):** Enforces valid state changes and guards (`BR-3`, `BR-4`, time checks for cancellation and no-show)[cite: 13, 35].

## How to Run Tests

From the repository root:

```bash
python -m unittest discover -s tests -v
```

## State Transition Verification Table

| From State | Event / Method | Guard / Condition | To State | Side Effects & Test Coverage |
| --- | --- | --- | --- | --- |
| Initial (none) | `book_appointment()` | Donor eligible, no active appointment (`BR-2`), `available_spots > 0` (`BR-1`) | `Booked` | Creates `Appointment`; sends SMS or queues retry (`6a`); covered in `test_main_success_scenario_books_and_sends_sms`, `test_extension_4a_*`, `test_extension_4b_*`, `test_extension_6a_*`[cite: 11, 13, 33, 35]. |
| `Booked` | `confirm_appointment()` | Status is `Booked` and slot has available capacity (`BR-3`) | `Confirmed` | Updates status; covered in `test_lifecycle_transitions_and_cancellation_frees_spot`[cite: 13, 35]. |
| `Booked` | `cancel_appointment()` | Status is active and `current_time < slot.start_at` (`BR-4`) | `Cancelled` | Updates status and frees slot spot; covered in `test_lifecycle_transitions_and_cancellation_frees_spot`[cite: 13, 35]. |
| `Confirmed` | `cancel_appointment()` | Status is active and `current_time < slot.start_at` (`BR-4`) | `Cancelled` | Updates status and frees slot spot[cite: 13, 35]. |
| `Confirmed` | `complete_appointment()` | Status is `Confirmed` | `Completed` | Terminal status; covered in `test_lifecycle_transitions_and_cancellation_frees_spot`[cite: 35]. |
| `Booked` | `mark_no_show()` | Status is active and `current_time >= slot.end_at` | `NoShow` | Terminal status; covered in `test_no_show_transition_after_slot_window`[cite: 35]. |
| `Confirmed` | `mark_no_show()` | Status is active and `current_time >= slot.end_at` | `NoShow` | Terminal status; covered in `test_no_show_transition_after_slot_window`[cite: 35]. |

## Model-to-Code Comparison (`convergence`, `divergence`, `absence`)

| Area / Element | Model Reference | Code Status | Comparison Notes |
| --- | --- | --- | --- |
| `Book Appointment` main path & branches `4a`, `4b`, `6a` | Lab 1 Use Case & Lab 3 Sequence Diagram[cite: 11, 33] | **convergence** | `AppointmentService.book_appointment` implements the happy path, duplicate active appointment check (`4a`), full-slot check (`4b`), and SMS retry fallback (`6a`)[cite: 11, 33]. |
| `AppointmentStatus` states (`Booked`, `Confirmed`, `Completed`, `Cancelled`, `NoShow`) | Lab 2 Class Diagram & Lab 3 State Diagram[cite: 24, 35] | **convergence** | All five states and guarded transitions are implemented in `Appointment` and `AppointmentService`[cite: 24, 35]. |
| Persistence layer & transactional locking | Lab 2 ERD (`APPOINTMENTS`, `DONATION_SLOTS`) & Lab 4 (`Relational Database`, `ADR-001`)[cite: 24, 46, 48] | **divergence** | The vertical slice uses in-memory dictionaries in `AppointmentService` rather than a relational database with SQL transactions/row locks (`ADR-001`[cite: 48]). |
| `Web Booking App` UI & HTTP endpoints | Lab 1 (`Browse Slots`, `Manage Slots`) & Lab 4 (`Web Booking App`, `Booking API`)[cite: 11, 46] | **absence** | No web UI, HTTP API routes, or nurse slot-creation endpoints are implemented yet in this vertical slice[cite: 11, 46]. |
