# Manual Screen-Reader Verification Checklist

Status: **prepared, not executed.** No screen-reader session has been run. Automated
axe scans in `frontend/e2e/accessibility.spec.ts` cover only detectable rule
violations; they do not replace this checklist. A step-by-step NVDA walkthrough
for a human operator is in `docs/NVDA_SESSION_GUIDE.md`.

Scope: customer discovery, booking and cancellation, authentication and session
lifecycle, and administrator event management.

## Required setup

- Fresh browser profile with the demo notice dismissed and the theme in both light
  and dark modes.
- Seeded demo events, a customer account with at least one confirmed booking, and
  an administrator account.
- Tools: NVDA (latest) with Firefox or Chrome on Windows; VoiceOver with Safari on
  macOS; optionally TalkBack with Chrome on Android.
- Screen reader speed reduced to a comfortable level for reviewers who do not use
  one daily. Stop speech with the reader's own control before reporting a defect.

## Recording results

Record every finding with: date, page or flow, screen reader and version, browser
and version, operating system, result (Pass / Issue / Blocked), concise finding,
severity (Critical / Serious / Moderate / Minor), and a screenshot or speech log.
Do not claim WCAG conformance from this checklist alone.

## Global checks on every page

- [ ] The document has a unique, descriptive title.
- [ ] One `h1` names the page; heading levels descend without skips.
- [ ] Landmarks are announced: banner, navigation, main, content information.
- [ ] The skip link is the first focusable control and moves focus to main content.
- [ ] Tab order follows the visual order; every focus stop has a visible ring.
- [ ] No keyboard trap outside a modal dialog; the mobile drawer traps focus and
      restores it to the trigger on Escape.
- [ ] Images either have meaningful alternative text or are silent as decorative.
- [ ] Links and buttons announce purpose without needing surrounding context.
- [ ] Form fields announce label, required state, and hint before the field value.
- [ ] Validation errors are announced and associated with the affected field.
- [ ] Status and error messages are announced without moving focus unexpectedly.
- [ ] At 200% zoom, content remains usable and reflows without loss.
- [ ] With reduced motion enabled, the hero canvas is not animated.

## Flow checks

### 1. Landing page

- [ ] The welcome heading is the first main landmark content.
- [ ] Decorative canvas and icons are silent.
- [ ] Primary discovery action is announced as a link and works with Enter.

### 2. Registration and login

- [ ] Required fields are announced before entry.
- [ ] A too-short password error is announced and linked to the password field.
- [ ] Mismatched confirmation is announced at the confirmation field.
- [ ] Invalid credentials produce one polite or assertive error message.
- [ ] The password visibility toggle announces its state and does not submit.
- [ ] Successful login announces the new page and focuses its heading.

### 3. Event discovery

- [ ] The search landmark and input label are announced.
- [ ] Category filters announce pressed state.
- [ ] Each event card reads as one coherent item: name, date, venue, price,
      availability, then the details link.
- [ ] Sold-out and demo badges are announced without reading decorative icons.
- [ ] Applying a filter announces the updated result count.
- [ ] Empty and error states are announced and offer an actionable retry.

### 4. Event details and reservation

- [ ] The event heading and availability are announced before the ticket form.
- [ ] Decrease and increase buttons announce their names and disabled state.
- [ ] The quantity field announces its label, minimum, maximum, and error.
- [ ] The estimated total updates and the change is understandable on demand.
- [ ] Reservation failure (including an inventory conflict) is announced.
- [ ] Reserve Tickets announces busy state while pending.

### 5. Booking confirmation

- [ ] Confirmation status, event heading, reference, tickets, and totals are read
      in a logical order.
- [ ] Both links have distinct purpose.

### 6. My bookings and cancellation

- [ ] Tabs announce their name, selected state, and position.
- [ ] Confirmed, cancelled, and past bookings read in a logical order.
- [ ] Cancel booking opens a dialog announced with its name and description.
- [ ] Focus moves inside the dialog and is trapped; Escape closes it and returns
      focus to the trigger.
- [ ] Confirm cancellation announces pending state and the refreshed status.
- [ ] Historical totals and booking references remain available.

### 7. Session expiry and logout

- [ ] Expiry returns to login with an explanation and without a silent failure.
- [ ] The account menu announces expanded state and its items.
- [ ] Logout returns to the public page; protected links then lead to login.

### 8. Mobile navigation drawer

- [ ] The trigger announces its name and expanded state.
- [ ] The drawer is announced as a modal dialog named Navigation menu.
- [ ] Focus enters the drawer, remains trapped, and returns on close.
- [ ] Background content is not reachable while the drawer is open.

### 9. Administrator event management

- [ ] The management table announces column headers and each row's event.
- [ ] Add Seats and Delete dialogs announce their titles and descriptions.
- [ ] Seat validation errors are announced; a failed operation keeps the dialog
      and entered values.
- [ ] The create/edit form groups fields under readable headings.
- [ ] Saving announces success by returning to the updated management table.
- [ ] Archived events disappear from discovery with an announced empty state.

### 10. Error and empty states

- [ ] Network failure messages are announced and a retry is reachable.
- [ ] Not-found and forbidden pages announce the status and heading.
- [ ] Loading placeholders announce status without flooding the reader.

## Session record

| Field | Value |
|---|---|
| Date | 2026-12-12 |
| Status | **Not conducted - blocked on a human screen-reader operator** |
| Reason | An AI agent cannot listen to or interpret screen-reader speech, so no honest manual findings can be produced without a person. |
| Automated coverage completed instead | axe scans of public, customer, dialog and admin pages pass in Chromium, Firefox and WebKit. |
| Findings reported | None from a manual session; the two contrast defects below came from the automated scans and were fixed. |
| Next step | A human runs this checklist with NVDA or VoiceOver and records findings. |

## Known findings from the automated pass

Two contrast failures were found by axe during QA-002 and corrected in
`MyBookingsPage.tsx`: inactive booking tabs and the ticket count inside the
cancellation dialog. Re-run the automated suite after any visual token change.

## Sign-off

| Field | Value |
|---|---|
| Reviewer | Pending (no session conducted) |
| Date | Pending |
| Screen reader / browser | Pending |
| Flows passed / failed | Pending |
| Critical or serious defects | Pending |
| Follow-up issues | Pending |
