# Blood donation appointments

Blood donation appointments is a small scheduling system for a blood donation center. Donors browse available donation slots and book an appointment for a chosen donation type, while nurses manage slots and mark appointments as completed or no-show. Today appointments are often coordinated by phone calls and paper or spreadsheet schedules, which leads to double-booked slots, missed reminders, and donors arriving when a slot is no longer available. The system keeps slot availability visible, prevents overlapping active bookings for the same donor, and sends SMS confirmations and reminders.

## Facts

| Item | Value |
| --- | --- |
| Human roles | Donor, Nurse |
| Main use case | Book Appointment |
| Entity with a life cycle | Appointment (`Booked`, `Confirmed`, `Completed`, `Cancelled`, `NoShow`) |
| External system | SMS Service |

## Business rules

| ID | Rule |
| --- | --- |
| BR-1 | A donation slot has a fixed capacity of at least 1 donor. Available slots equal slot capacity minus appointments in `Booked` or `Confirmed` status. |
| BR-2 | A donor has at most one active appointment (`Booked` or `Confirmed`) at a time. |
| BR-3 | A nurse can confirm an appointment only while the slot still has available capacity. |
| BR-4 | A donor can cancel a `Booked` or `Confirmed` appointment before the scheduled slot time. |
