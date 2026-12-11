# Passora — Frontend and Design Specification

## 1. Design Direction

Passora should feel like a modern, premium event discovery and ticket reservation platform.

Design characteristics:

- Minimal, editorial, and professional.
- Generous whitespace and clear visual hierarchy.
- Strong typography with restrained violet accents.
- High-quality event imagery where applicable.
- Consistent components across customer and administrative interfaces.
- Responsive, accessible, and interaction-focused.
- Light theme only.

Avoid excessive gradients, glassmorphism, decorative animations, oversized headings, unnecessary badges, and inconsistent component styling.

The interface should prioritize event discovery, decision-making, and booking completion.

## 2. Design System

### 2.1 Brand Identity

| Property | Specification |
|---|---|
| Product name | Passora |
| Brand personality | Modern, reliable, refined, approachable |
| Visual direction | Premium minimalism |
| Primary accent | Violet |
| Theme | Light |
| Logo direction | Minimal wordmark with optional ticket-inspired symbol |

Proposed tagline:

    Discover experiences. Make them yours.

The tagline and logo treatment may be refined during frontend implementation.

### 2.2 Color Tokens

Approved primary palette:

| Token | Hex | Usage |
|---|---|---|
| background | #F8F9FC | Application background |
| surface | #FFFFFF | Cards, forms, panels |
| foreground | #18181B | Primary text |
| primary | #6D28D9 | Primary actions and active states |
| success | #16A34A | Successful operations |
| danger | #DC2626 | Errors and destructive actions |

Proposed supporting palette:

| Token | Hex | Usage |
|---|---|---|
| primary-hover | #5B21B6 | Primary button hover |
| primary-subtle | #F5F3FF | Selected and highlighted surfaces |
| muted-foreground | #52525B | Secondary text |
| border | #E4E4E7 | Decorative boundaries |
| input-border | #A1A1AA | Interactive field boundaries |
| muted | #F4F4F5 | Secondary surfaces |
| warning | #92400E | Warning text |
| warning-subtle | #FFFBEB | Warning background |
| success-subtle | #F0FDF4 | Success background |
| danger-subtle | #FEF2F2 | Error background |

Define semantic CSS variables and integrate them with Tailwind and shadcn/ui.

Do not scatter arbitrary hexadecimal values throughout components.

Use darker accessible text variants when necessary. Verify contrast rather than assuming every brand color satisfies accessibility requirements.

### 2.3 Typography

Proposed primary font: Inter, with a system sans-serif fallback.

Use a single font family unless a second family provides a clear visual benefit.

| Element | Size | Weight |
|---|---|---|
| Hero heading | 36–48px | 700 |
| Page heading | 28–32px | 600–700 |
| Section heading | 20–24px | 600 |
| Card heading | 16–18px | 600 |
| Body | 14–16px | 400 |
| Button and label | 14px | 500–600 |
| Supporting metadata | 12–14px | 400–500 |

Scale large headings down on mobile.

Use readable line heights, consistent capitalization, and restrained font weights.

### 2.4 Spacing and Shape

Use a consistent 4px-based spacing system.

    4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80px

Proposed component dimensions:

| Element | Specification |
|---|---|
| Buttons and inputs | Minimum 44px height |
| Small component radius | 6–8px |
| Card radius | 12px |
| Large panel radius | 16px |
| Page horizontal padding | 16px mobile; 24–32px desktop |
| Content maximum width | 1280px |
| Section spacing | 32–64px |
| Card spacing | 16–24px |

Use subtle borders and restrained shadows. Reserve stronger elevation for dialogs and floating menus.

### 2.5 Icons and Imagery

Use Lucide React for consistent iconography.

- Use icons with text for unfamiliar actions.
- Provide accessible names for icon-only controls.
- Avoid emoji as primary interface icons.
- Maintain consistent icon sizes and stroke weights.

Event imagery [P1]:

- Use curated local assets representing each supported event category.
- Prefer landscape images with a consistent 16:9 ratio.
- Use object-fit: cover.
- Provide meaningful alternative text when images convey information.
- Use category-based fallback artwork when images are unavailable.
- Optimize image size and lazy-load below-the-fold assets.
- Use original or appropriately licensed assets.

Do not introduce image-upload infrastructure or unreliable external image URLs.

## 3. Responsive Layout System

Use a mobile-first implementation.

| Viewport | Layout |
|---|---|
| Below 640px | Single-column content and compact navigation |
| 640–767px | Wider cards and flexible forms |
| 768–1023px | Two-column discovery grid |
| 1024–1279px | Three-column grid and desktop navigation |
| 1280px and above | Three or four columns within bounded content |

These breakpoints follow proposed Tailwind defaults.

### Customer Layout

Desktop:

    Header / Navigation
    Main content container
    Page-specific content
    Footer

Mobile:

    Compact header
    Stacked page content
    Collapsible navigation
    Footer

### Administrative Layout

Desktop:

    Sidebar | Top bar
    Sidebar | Main content
    Sidebar | Main content

Mobile:

    Header with menu trigger
    Collapsible navigation drawer
    Full-width content

The admin sidebar should be approximately 240–256px wide on desktop.

Administrative tables may use controlled horizontal scrolling or responsive record cards on smaller screens.

Avoid horizontal overflow across the entire page.

## 4. Navigation and Routes

The following route names are proposed frontend contracts.

| Route | Access | Page |
|---|---|---|
| / | Public | Landing page |
| /login | Public | Login |
| /register | Public | Registration |
| /events | Authenticated or public [P1] | Event discovery |
| /events/:eventId | Authenticated or public [P1] | Event details |
| /bookings/confirmation/:bookingId | Authenticated | Booking confirmation |
| /my-bookings | Authenticated | Personal bookings |
| /admin | ADMIN | Admin entry point |
| /admin/events | ADMIN | Event management |
| /admin/events/new | ADMIN | Create event |
| /admin/events/:eventId/edit | ADMIN | Edit event |
| /admin/overview | ADMIN [P1] | Dashboard metrics |
| /403 | Restricted | Permission denied |
| * | Any | Not-found page |

The /admin route redirects to event management until the overview page is implemented.

Before public discovery is available, guest access to event listings redirects to login.

Use internal redirect destinations to resume intended navigation after authentication.

### Customer Navigation

Guest:

    Passora | Explore Events | Log In | Sign Up

Authenticated customer:

    Passora | Explore Events | My Bookings | Account Menu

Administrator:

    Passora | Explore Events | My Bookings | Admin | Account Menu

The account menu contains user identity and logout.

Highlight the active navigation destination.

### Admin Navigation

    Overview [P1]
    Manage Events
    Create Event
    View Customer Site
    Log Out

Do not display navigation items for unavailable functionality.

## 5. Page Specifications

### 5.1 Landing Page

Purpose: Introduce Passora and guide visitors toward event discovery.

Desktop composition:

    Navigation
    Hero section
    Event categories
    Featured upcoming events [P1]
    How Passora works
    Final discovery CTA
    Footer

Hero content:

- Concise value proposition.
- One primary action: Explore Events.
- Optional secondary action: Create Account.
- Editorial event imagery or restrained visual composition.

Suggested headline:

    Your next great experience starts here.

Category section:

- Concerts
- Conferences
- Sports
- Theatre

Category cards navigate to discovery with the corresponding filter.

Before public discovery is implemented, do not display fabricated featured events. Use static category navigation and product information instead.

After public discovery is available, featured events must come from the real API.

Keep the landing page focused. Avoid testimonials, invented statistics, fake partnerships, and unsupported marketing claims.

### 5.2 Login Page

Purpose: Authenticate existing users.

Layout:

- Centered authentication form.
- Optional editorial image panel on larger screens.
- Compact single-column form on mobile.

Fields:

    Email address
    Password

Components:

- Visible field labels.
- Password visibility toggle.
- Submit button.
- Link to registration.
- Inline validation and server-error feedback.

Behaviour:

- Validate required fields before submission.
- Disable submit while authentication is pending.
- Display generic invalid-credentials feedback.
- Establish in-memory authentication state on success.
- Resume a safe intended destination when available.
- Otherwise redirect USER accounts to discovery.
- Redirect ADMIN accounts to administration by default.

Do not include password recovery links because password recovery is outside scope.

### 5.3 Registration Page

Fields:

    Full name
    Email address
    Password
    Confirm password

Confirm password is a client-side field and is not submitted to the API.

Display the approved password length requirement.

Do not impose additional password composition rules.

On successful registration:

    Show success feedback
        -> Navigate to login
        -> Allow the user to authenticate

Display duplicate-email errors near the email field.

Do not include a role selector.

### 5.4 Event Discovery Page

Purpose: Enable efficient event browsing and filtering.

Desktop layout:

    Page heading and description
    Search bar
    Category filter chips
    Expandable advanced filters
    Active filters and result count
    Event card grid
    Pagination [P1]

Mobile layout:

    Page heading
    Search bar
    Horizontally scrollable category chips
    Filter button
    Single-column event cards
    Pagination [P1]

Search and filters:

| Control | Behaviour |
|---|---|
| Search input | Event name |
| Venue input | Venue substring |
| Category chips | All, Concert, Conference, Sports, Theatre |
| Date range | Optional start and end dates |
| Price range | Optional minimum and maximum |
| Clear filters | Reset all filters |
| Apply filters | Execute validated advanced search |

Proposed search debounce: 300ms.

Use URL search parameters where practical so filter state survives navigation.

Reset pagination when filters change.

Convert local date selections into timezone-aware API values.

Display active filters and allow individual removal.

Do not provide sorting options unsupported by the API.

### Event Card

Each card contains:

- Category image or fallback artwork.
- Category label.
- Event name.
- Date and local start time.
- Venue.
- Ticket price.
- Availability indicator.
- View Event action.

Card states:

| State | Presentation |
|---|---|
| Available | Normal card with active action |
| Sold out | Clear sold-out label; details remain accessible |
| Low inventory | Optional subtle availability indicator [P1] |
| Loading | Layout-preserving skeleton [P1] |
| Image unavailable | Category fallback |

Avoid showing unsupported organizer names, ratings, popularity, or attendance figures.

### Discovery Empty States

Distinguish:

- No upcoming events.
- No events matching selected filters.
- Unable to retrieve events.

Provide Clear Filters or Retry actions as appropriate.

### 5.5 Event Details Page

Purpose: Provide event information and enable ticket selection.

Desktop:

    Breadcrumb / Back navigation
    Event title and category
    Event image
    Event information | Booking summary panel
    Event metadata    | Ticket quantity
                      | Price calculation
                      | Booking action

Mobile:

    Event image
    Event title
    Date and venue
    Event information
    Ticket selection
    Booking summary
    Booking action

Display:

- Event name and code.
- Category.
- Date and time.
- Venue.
- Current ticket price.
- Current available seats.

Do not fabricate descriptions, schedules, organizer profiles, or venue addresses that are not present in the API.

### Ticket Quantity Selector

Use a stepper with:

    Decrease button
    Quantity input
    Increase button

Initial quantity: 1 when inventory is available.

Disable decrement at one and increment at current available inventory.

Support accessible keyboard input.

Reject invalid quantities and display clear feedback.

### Booking Summary

Display:

    Ticket price
    Selected quantity
    Total booking value
    Reserve Tickets button

Calculate the displayed estimate without binary floating-point rounding errors.

The backend response remains authoritative for the final price.

Do not add taxes, convenience fees, discounts, or payment fields.

### Booking Interaction

    Select quantity
        -> Review booking summary
        -> Submit reservation
        -> Disable repeated submissions
        -> Receive backend response
        -> Navigate to confirmation

If public discovery is enabled, unauthenticated users must log in before booking.

Preserve the intended event destination after login. Do not automatically submit a booking without renewed user confirmation.

Disable reservation when the event is sold out or has started.

For inventory conflicts, refresh event details and ask the user to review the updated quantity.

For ambiguous network failures, follow the retry policy in API_CONTRACT.md.

### 5.6 Booking Confirmation Page

Purpose: Clearly communicate successful reservation.

Display:

- Success indicator.
- Booking reference.
- Event name.
- Date and venue.
- Ticket quantity.
- Confirmed unit price.
- Confirmed total booking value.
- Booking status.
- View My Bookings action.
- Explore More Events action.

Use the successful BookingResponse as the source of confirmation data.

Do not generate a confirmation from frontend estimates.

The confirmation route may use mutation response data and fall back to the matching record in personal booking history.

If the record cannot be retrieved, provide an appropriate unavailable state and navigation to My Bookings.

Do not display payment success, QR codes, or downloadable tickets.

### 5.7 My Bookings Page

Purpose: Allow users to review and manage personal reservations.

Layout:

    Page heading
    Upcoming | Past | Cancelled tabs
    Booking card collection
    Empty state when applicable

Each booking card displays:

- Event image or category fallback.
- Event name.
- Date and venue.
- Booking reference.
- Ticket quantity.
- Historical total price.
- Booking timestamp.
- Booking status.
- Cancellation action when eligible.

Use the lifecycle classification defined in REQUIREMENTS.md.

Past and cancelled bookings must remain visible.

Do not recalculate historical prices from current event pricing.

### Cancellation Interaction

    Select Cancel Booking
        -> Confirmation dialog
        -> Display event and ticket quantity
        -> Confirm cancellation
        -> Submit request
        -> Display result
        -> Refresh booking history and event inventory

The dialog must clearly communicate that the reservation will be cancelled.

Do not describe cancellation as a financial refund.

Disable repeated cancellation submissions while pending.

If eligibility changes before submission, display the backend conflict and refresh relevant data.

### 5.8 Admin Event Management Page

Purpose: Provide efficient event and inventory management.

Desktop layout:

    Sidebar
    Page heading and Create Event button
    Search and filters
    Event management table
    Pagination [P1]

Recommended table columns:

| Column | Content |
|---|---|
| Event | Name and code |
| Category | Category label |
| Date | Local event start |
| Price | INR ticket price |
| Capacity | Total capacity |
| Available | Available seats |
| Status | Derived event state |
| Actions | Edit, Add Seats, Delete |

Use compact rows, clear alignment, and readable numeric values.

On mobile, use responsive record cards or a controlled scrollable table.

Administrative operations must remain discoverable without requiring hover interactions.

Use backend data for all inventory and status displays.

### 5.9 Create Event Page

Organize the form into three sections.

Event information:

    Event code
    Event name
    Category
    Venue

Scheduling:

    Event date
    Event time
    Local timezone indication

Pricing and inventory:

    Ticket price (INR)
    Initial available seats

Actions:

    Cancel
    Create Event

Use a select control for categories.

Convert the local scheduling input into a timezone-aware timestamp.

Show the current timezone near date and time controls.

Validate required fields, numeric boundaries, and scheduling input.

Free events and zero initial capacity must remain valid.

On success, navigate to event management and display confirmation feedback.

### 5.10 Edit Event Page

Reuse the event form component where practical.

Load current event information before enabling editing.

Additional inventory information:

    Total capacity
    Available seats
    Allocated seats

Allocated seats may be displayed as:

    total_capacity - available_seats

Allow capacity reductions through the approved update contract.

Do not allow direct editing of available_seats.

Capacity increases use the Add Seats interaction.

Display contextual guidance when confirmed bookings prevent rescheduling.

The backend remains authoritative if the event changes after the form loads.

Warn about unsaved changes before abandoning a modified form where practical.

### 5.11 Add Seats Dialog

Display:

    Event name
    Current total capacity
    Current available seats
    Additional seats input
    Projected total capacity
    Projected available seats

Validate the additional quantity as a positive integer.

Actions:

    Cancel
    Add Seats

On success, refresh event data and display updated inventory.

On conflict, preserve appropriate input and refresh current event information.

### 5.12 Delete Event Dialog

Use a destructive confirmation dialog.

Display:

- Event name and code.
- Explanation that the event will be removed from normal discovery.
- Notice that historical booking records are preserved.

Actions:

    Keep Event
    Delete Event

Do not remove the event from the UI until the backend confirms success.

If confirmed bookings prevent deletion, display the relevant business-rule error.

Do not implement bulk deletion.

### 5.13 Admin Overview [P1]

Display database-backed summary metrics:

- Upcoming events.
- Sold-out events.
- Confirmed bookings.
- Confirmed tickets.
- Available upcoming seats.
- Confirmed booking value.

Include a compact upcoming-event management preview and quick links to create or manage events.

Do not label booking value as revenue.

Avoid decorative charts without meaningful data.

Charts, trends, and advanced analytics are not required.

## 6. Reusable Component System

Build shared components only when reuse or consistency justifies them.

| Component | Responsibility |
|---|---|
| Button | Primary, secondary, outline, ghost, destructive variants |
| Input | Accessible text and numeric fields |
| Select | Category and option selection |
| FormField | Label, description, validation message |
| PasswordInput | Password visibility control |
| Card | Consistent content surface |
| StatusBadge | Event and booking states |
| Dialog | Modal interaction |
| ConfirmDialog | Destructive and consequential confirmations |
| Toast | Temporary operation feedback |
| EmptyState | Empty collection presentation |
| ErrorState | Recoverable error presentation |
| LoadingState | Basic loading feedback |
| Skeleton [P1] | Layout-preserving loading placeholders |
| EventCard | Discovery event representation |
| BookingCard | Personal booking representation |
| EventForm | Shared create and edit fields |
| TicketQuantitySelector | Ticket quantity selection |
| BookingSummary | Estimated or confirmed booking value |
| FilterPanel | Discovery filtering |
| Pagination [P1] | Collection navigation |
| DataTable | Administrative records |

Prefer selected shadcn/ui components for accessible primitives.

Customize them using Passora's design tokens.

Avoid creating wrappers that provide no additional behaviour or consistency.

## 7. Interaction Standards

### Buttons

Primary actions use violet styling.

Secondary actions use neutral or outlined styling.

Destructive actions use clearly identifiable danger styling.

Every interactive component must support:

- Default state.
- Hover state.
- Keyboard focus state.
- Disabled state where applicable.
- Pending state for asynchronous actions.

### Forms

Use React Hook Form and Zod.

- Keep visible labels.
- Identify required fields.
- Display validation near the relevant input.
- Preserve valid input after recoverable errors.
- Map backend field errors to corresponding controls.
- Display operation-level conflicts separately.
- Disable duplicate submissions.
- Focus the first invalid field where appropriate.

Client validation must align with the approved API contract.

### Notifications

Use toasts for concise success and non-blocking feedback.

Use inline messages for form validation and actionable conflicts.

Use page-level error states for failed resource retrieval.

Do not rely exclusively on disappearing notifications for critical errors.

### Dialogs

- Use meaningful titles and descriptions.
- Trap focus while open.
- Restore focus when closed.
- Support Escape dismissal where safe.
- Keep destructive actions visually distinct.
- Prevent accidental repeated confirmation.

### Motion [P1]

Use subtle CSS transitions, approximately 120–200ms.

Appropriate uses:

- Button feedback.
- Card hover.
- Dialog appearance.
- Navigation transitions.
- Skeleton loading.

Respect prefers-reduced-motion.

Avoid unnecessary animation libraries and distracting movement.

## 8. API and State Integration

Follow the architecture in ARCHITECTURE.md and schemas in API_CONTRACT.md.

Use:

- Centralized API client.
- Feature-specific API functions.
- TanStack Query for server state.
- React Context for authentication.
- React Hook Form and Zod for forms.
- Local component state for transient interactions.

Do not maintain duplicate copies of server data in global state.

### Query Behaviour

Proposed defaults:

| Setting | Default |
|---|---|
| Discovery stale time | 30 seconds |
| Event detail stale time | 0 seconds |
| Personal booking stale time | 0 seconds |
| Admin event stale time | 0 seconds |
| Read retries | At most one for transient failures |
| Mutation retries | Disabled |
| Refetch on window focus | Enabled for inventory-sensitive data |

These values are initial configuration choices, not measured performance requirements.

Invalidate affected query groups after successful mutations according to ARCHITECTURE.md.

Do not optimistically deduct or restore authoritative ticket inventory.

Cancel or disregard outdated requests when filters or authenticated identity change.

### Authentication States

| State | Behaviour |
|---|---|
| Guest | Public navigation and permitted pages |
| Authenticated USER | Customer workflows |
| Authenticated ADMIN | Customer and admin workflows |
| Expired session | Clear session and redirect to login |
| Forbidden | Display permission-denied state |

Keep authentication state in memory only.

Do not persist access tokens in browser storage.

On logout, remove sensitive cached data and prevent pending requests from repopulating it.

### Error Handling

Use stable backend error codes to select appropriate feedback.

| Error | Frontend response |
|---|---|
| INVALID_CREDENTIALS | Inline login error |
| EMAIL_ALREADY_EXISTS | Email field error |
| EVENT_CODE_ALREADY_EXISTS | Event code field error |
| INSUFFICIENT_SEATS | Refresh inventory and review quantity |
| EVENT_ALREADY_STARTED | Disable unavailable operation |
| EVENT_HAS_CONFIRMED_BOOKINGS | Explain operation restriction |
| CAPACITY_BELOW_ALLOCATED_SEATS | Display capacity validation feedback |
| BOOKING_ALREADY_CANCELLED | Refresh booking history |
| TOKEN_EXPIRED | Clear session and redirect |
| FORBIDDEN | Permission-denied feedback |
| RATE_LIMIT_EXCEEDED | Display retry guidance |
| SERVICE_UNAVAILABLE | Recoverable service error |

Unexpected errors receive safe generic feedback.

Do not expose raw backend exception messages.

## 9. Loading, Empty and Error States

Every data-driven page must explicitly support:

    Initial loading
    Successful content
    Empty collection
    Background refresh
    Recoverable error
    Unavailable resource

Use loading indicators that preserve layout where practical.

Keep existing content visible during non-disruptive background refreshes.

Do not present an empty collection while its initial request is still pending.

Use retry controls for recoverable retrieval failures.

Distinguish between network failure, missing resources, and business conflicts.

Prevent indefinite loading states.

## 10. Formatting and Localization

### Currency

Display INR using consistent Indian currency formatting.

Examples:

    ₹499.99
    ₹1,499.00
    ₹1,25,000.00

Use a shared formatter.

Preserve exact monetary values from the API.

For client-side multiplication, use integer minor units or another approved decimal-safe approach.

### Dates

Convert UTC timestamps to the user's local timezone.

Example:

    20 Jan 2027, 7:00 PM

Use consistent formatting across cards, details, bookings, and administrative tables.

Display timezone information when scheduling events.

### Status Labels

| Backend or derived state | Display label |
|---|---|
| AVAILABLE | Available |
| SOLD_OUT | Sold out |
| STARTED | Started |
| CONFIRMED | Confirmed |
| CANCELLED | Cancelled |
| ARCHIVED | Archived, when relevant |

Use text and visual styling together. Never communicate state through color alone.

## 11. Accessibility

Target WCAG 2.2 AA fundamentals.

Requirements:

- Semantic HTML and meaningful landmarks.
- Logical heading hierarchy.
- Accessible names for interactive controls.
- Visible keyboard focus.
- Full keyboard navigation.
- Associated form labels and error descriptions.
- Accessible dialog focus management.
- Meaningful image alternative text.
- Minimum 4.5:1 contrast for normal text.
- Minimum 3:1 contrast for qualifying large text.
- Appropriate contrast for interactive boundaries and focus indicators.
- Comfortable touch targets.
- Reduced-motion support.
- Screen-reader announcements for important dynamic feedback.
- Responsive content without unnecessary horizontal scrolling.

Use native HTML controls where practical.

Do not claim formal accessibility compliance without verification.

## 12. Frontend Performance

- Lazy-load route bundles where justified.
- Optimize and appropriately size event images.
- Debounce search requests.
- Cancel outdated retrieval requests.
- Avoid unnecessary global state updates.
- Use stable list keys based on resource UUIDs.
- Avoid excessive dependencies and premature memoization.
- Use server-side pagination when implemented.
- Keep production builds free from development-only mock behaviour.

Measure performance before introducing additional optimization infrastructure.

## 13. Frontend Verification

Testing details belong in TESTING.md.

Required frontend verification includes:

- Authentication forms and protected navigation.
- Role-based navigation.
- Discovery and filter interactions.
- Ticket quantity boundaries.
- Booking submission and confirmation.
- Booking cancellation.
- Administrative forms and dialogs.
- Loading, empty, and error states.
- Session expiration.
- Responsive layouts.
- Keyboard interaction and accessible labels.

Proposed manual viewport checks:

    375px mobile
    768px tablet
    1024px small desktop
    1440px desktop

Test real API integration in addition to controlled frontend mocks.

Do not ship mock data as production functionality.

## 14. Proposed Defaults Requiring Confirmation

| Item | Proposed default |
|---|---|
| Font family | Inter |
| Logo | Minimal wordmark with optional ticket symbol |
| Tagline | Discover experiences. Make them yours. |
| Supporting colors | Section 2.2 |
| Typography and spacing | Sections 2.3 and 2.4 |
| Frontend routes | Section 4 |
| Authentication redirect | USER to discovery; ADMIN to management |
| Search debounce | 300ms |
| Query configuration | Section 8 |
| Confirmation recovery | Retrieve matching personal booking |
| Low-inventory indicator | Five or fewer remaining seats [P1] |
| Currency calculation | Integer minor units |
| Responsive verification | Section 13 |

These defaults may be refined through approved implementation and visual review.

Do not add dependencies solely to implement decorative features.

## 15. Frontend Definition of Done

The frontend is complete when:

- All mandatory customer and administrative workflows operate.
- Every mutation uses the real backend API.
- Authentication and session handling work consistently.
- Forms and controls enforce appropriate client validation.
- Booking and cancellation feedback reflects actual server results.
- Inventory changes refresh affected views.
- Loading, empty, error, and conflict states are implemented.
- Mobile, tablet, and desktop layouts remain usable.
- Keyboard navigation and accessibility fundamentals are verified.
- Visual styling follows the shared design system.
- Frontend tests, type checks, linting, and production build pass.
- No fabricated content or unsupported functionality is presented.
- Actual application screenshots are captured for README.md.
- Deferred enhancements are documented.
