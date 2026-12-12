# NVDA Screen-Reader Session Guide

Status: **prepared for a human operator; not executed.** This guide complements
`docs/SCREEN_READER_CHECKLIST.md`. An AI agent cannot listen to or interpret
screen-reader speech, so the findings below must be filled in by a person.

## 1. Preparation

Environment:

- Windows 10 or 11 with the latest NVDA, Chrome or Firefox, and the Passora
  frontend and backend running locally against a **disposable development
  database** (never production).
- Seed demo events and provision one administrator and one customer account.
  Use test-only passwords.
- Headphones are optional; keep the room quiet.

Steps:

1. Start NVDA with `Ctrl+Alt+N`.
2. Open NVDA menu > Tools > Speech Viewer so every announcement is also shown
   as text. This is the primary evidence for the session.
3. Open the browser at `http://localhost:5173` and maximise the window.
4. Note NVDA version, browser version, Windows version and date in the record
   table.

Useful NVDA keys:

| Key | Purpose |
|---|---|
| `Insert+Space` | Toggle browse/focus mode |
| `H` / `Shift+H` | Next / previous heading |
| `D` | Next landmark |
| `F` | Next form field |
| `B` | Next button |
| `K` | Next link |
| `T` | Next table |
| `Tab` / `Shift+Tab` | Move through focusable controls |
| `Enter` / `Space` | Activate the focused control |
| `Insert+Q` | Quit NVDA |

Record each step as Pass, Issue or Blocked, with the spoken output and a
severity (Critical / Serious / Moderate / Minor).

## 2. Login

1. Navigate to `/login`.
   Expected: "Log in to Passora" heading; email and password fields labelled;
   a "Log in" button; the page is reachable by headings and landmarks.
2. Tab to the email field and type the customer email.
   Expected: "Email address, edit text".
3. Tab to the password field and type the password.
   Expected: "Password, password edit"; the show-password button has a name.
4. Tab to "Log in" and press Enter.
   Expected: no unexpected silence; the events page heading is announced after
   navigation.
5. Repeat with a wrong password.
   Expected: an alert such as "Invalid email or password" is announced.

## 3. Event discovery

1. On `/events`, read from the top.
   Expected: "Explore events" heading, search landmark, "Search events" field.
2. Type part of an event name, activate "Search".
   Expected: the result count and matching event cards are announced.
3. Tab through the category buttons.
   Expected: each announces its name and pressed state ("Concert, toggle
   button, not pressed").
4. Move to an event card by heading.
   Expected: the heading, date, venue, price, availability and "View Event"
   link are read in a logical order; decorative icons are silent.

## 4. Ticket booking

1. Activate "View Event".
   Expected: the event heading and availability are announced.
2. Tab to "Ticket quantity" and the "Increase tickets" / "Decrease tickets"
   buttons.
   Expected: names and disabled states are announced; the quantity value is
   read with its label.
3. Increase to two tickets.
   Expected: the estimated total change is discoverable.
4. Activate "Reserve Tickets".
   Expected: a busy state while pending, then the confirmation page.
5. On the confirmation page.
   Expected: "Booking confirmed", event name, reference, tickets and totals in
   a logical order.

## 5. Cancellation

1. Activate "View My Bookings".
   Expected: "My bookings" heading and a tab list named "Booking lifecycle"
   with Upcoming, Past and Cancelled tabs and selected state.
2. Find the confirmed booking and activate "Cancel booking".
   Expected: a dialog named "Cancel booking" with its description; focus moves
   inside.
3. Tab through the dialog.
   Expected: focus is trapped; "Keep booking" and "Confirm cancellation" are
   named; Escape closes and returns focus to the trigger.
4. Activate "Confirm cancellation".
   Expected: pending state, then the refreshed booking appears under the
   Cancelled tab with status CANCELLED.

## 6. Administrator workflow

1. Log out, log in as the administrator.
   Expected: the management page heading "Manage events" and the
   "Administration" navigation landmark.
2. Review the events table.
   Expected: column headers are announced, and each row reads event, category,
   date, price, capacity, available seats and actions.
3. Activate "Create Event".
   Expected: "Create event" heading and grouped fields (Event information,
   Presentation, Scheduling, Pricing and inventory).
4. Submit empty, then correct fields.
   Expected: each validation error is announced and associated with its field.
5. Fill the required fields and activate "Create event".
   Expected: return to the management table with the new event.
6. On the new row activate "Edit", change the name and capacity, then "Save
   changes".
   Expected: the updated row is announced.
7. Activate "Add Seats", enter 5 and confirm.
   Expected: dialog title and description are announced; validation errors are
   announced; the updated availability appears.
8. Activate "Delete", review the confirmation dialog, then "Delete Event".
   Expected: the event leaves management and discovery.

## 7. Session and error states

- Wait for the session to expire.
  Expected: return to login with an announced explanation.
- Open a protected page while logged out.
  Expected: redirect to login, not a silent blank page.
- Open `/admin/events` as the customer.
  Expected: "Access denied" heading and 403 text.

## 8. Findings record

| # | Workflow | Step | Expected | Spoken output | Result | Severity | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | |

Session summary:

| Field | Value |
|---|---|
| Reviewer | Pending |
| Date | Pending |
| NVDA / browser / Windows | Pending |
| Flows passed / failed | Pending |
| Critical or serious defects | Pending |
| Follow-up issues | Pending |

Do not claim WCAG conformance from this session alone. Automated axe scans
already pass in Chromium, Firefox and WebKit, but they do not replace a human
screen-reader review.
