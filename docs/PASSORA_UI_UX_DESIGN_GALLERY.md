# PASSORA — PREMIUM CINEMATIC UI/UX REDESIGN
## Implementation-Ready Design & Engineering Specification

**Document version:** 2.0  
**Design concept:** Passora — Afterdark  
**Implementation priority:** P1 visual enhancement  
**Target:** React + TypeScript + Tailwind CSS 4  
**Primary objective:** Transform the existing Passora interface into a premium, cinematic event-discovery and ticket-reservation platform without compromising functionality, accessibility, performance, or verified backend behavior.

---

# 1. PROJECT OBJECTIVE

Passora currently functions as an event discovery and ticket booking application with customer and administrator experiences.

The existing interface uses a predominantly off-white background, conventional cards, simple navigation, and functional layouts.

Although usable, the presentation lacks the atmosphere, depth, differentiation, and visual hierarchy expected of a premium entertainment platform.

The redesign must establish a distinct identity built around three principles:

1. **Immersive discovery:** Browsing concerts, theatre performances, and sporting events should feel exciting and visually engaging.
2. **Effortless transactions:** Ticket booking, cancellations, authentication, and inventory operations must remain clear and efficient.
3. **Professional administration:** Administrative workflows must be structured, readable, and visually consistent without unnecessary visual effects.

The application must feel like a unified product rather than disconnected screens assembled from generic components.

## 1.1 Core design requirements

The redesign MUST deliver:

- Light, dark, and system-controlled theme modes.
- A distinctive cinematic dark appearance.
- A redesigned landing page.
- A responsive desktop and mobile navigation system.
- A restrained, animated Canvas 2D hero background.
- Image-led event discovery and event-detail layouts.
- Premium event cards with usable interaction states.
- Clear booking and ticket-quantity interactions.
- Refined customer booking-history screens.
- A professional administrator sidebar and event-management workspace.
- Visually consistent forms, buttons, dialogs, tables, filters, and notifications.
- Stable loading, empty, error, and success states.
- Keyboard accessibility and reduced-motion support.
- Responsive behavior across desktop, tablet, and mobile.
- Regression protection for all existing customer and administrator journeys.

## 1.2 Non-negotiable constraints

Do not redesign or alter backend business rules.

Preserve:

- Authentication and JWT behavior.
- USER and ADMIN permissions.
- Registration and login contracts.
- Event creation, modification, and archival.
- Event search and filtering.
- Ticket availability and quantity validation.
- Booking and cancellation behavior.
- Price calculations and historical booking snapshots.
- Inventory locking and concurrency protections.
- Existing API endpoints and response contracts.
- The 60-event demo catalogue.
- Fictional-event labels and photographic attribution.
- Existing tests unless legitimately updated for approved behavior changes.

This work is a frontend enhancement, not an opportunity to rebuild the application architecture.

Do not introduce payment processing, assigned seating, QR validation, fabricated analytics, or other unapproved features.

---

# 2. DESIGN INSPIRATION AND ADAPTATION

Use the following concept references to inform visual decisions:

### Reference A — Dribbble: Dark Event Booking

https://dribbble.com/shots/26087870-Engaging-Dark-Themed-Event-Booking-App-UI

Adopt the overall design principles of:

- Deep dark backgrounds.
- High-impact event photography.
- Distinctive featured-event treatments.
- Well-separated navigation and filtering.
- Strong title-to-metadata contrast.
- Prominent ticket-related actions.

Do not copy the original composition, artwork, illustrations, or branding.

### Reference B — Dribbble: Event App UI Design

https://dribbble.com/shots/25431611-Event-App-UI-Design

Adapt:

- Editorial event presentation.
- Image-first discovery.
- Strong event-detail hierarchy.
- Clear booking actions.
- Lightweight visual depth.

### Reference C — Dribbble: Dark and Light Event Booking

https://dribbble.com/shots/24804507-Event-Booking-App-Dark-Light-Mode

Adapt:

- Consistent component design between themes.
- Balanced surfaces and contrasts.
- Equivalent visual hierarchy in both appearances.

### Reference D — Mobbin: Event Detail Screens

https://mobbin.com/explore/web/screens/event-detail

Use as a structural reference for:

- Event information hierarchy.
- Reservation placement.
- Date and venue metadata.
- Booking actions.
- Responsive content organization.

### Reference E — Mobbin: Event Dashboards

https://mobbin.com/explore/web/screens/event-dashboard

Use for:

- Administrator navigation.
- Clear tabular information.
- Filters and action placement.
- Dense management layouts.

### Reference F — Mobbin: Booking Flows

https://mobbin.com/explore/web/flows/booking-reserving

Use for:

- Quantity selection.
- Price review.
- Booking confirmation.
- Error recovery.

**Important:** These references describe desired design principles. They are not templates to reproduce. Passora's design must remain original.

---

# 3. VISUAL IDENTITY

## 3.1 Design personality

Passora should feel:

- Cinematic.
- Confident.
- Elegant.
- Modern.
- Immersive.
- Clear.
- Trustworthy.

Avoid:

- Excessive neon.
- Random gradients.
- Oversized glowing borders.
- Constant animations.
- Unnecessary glassmorphism.
- Excessive shadows.
- Decorative elements inside business-critical forms.
- Overcrowded dashboards.
- Large empty sections with no informational purpose.

The interface should feel more like a curated entertainment platform than a standard CRUD application.

## 3.2 Default visual direction

**Dark mode is the recommended first-visit appearance for the landing and discovery experience.**

However, the application must fully support light mode.

The selected theme must apply consistently across customer and administrator screens.

Do not independently switch themes between pages.

Use a user-controlled theme setting:

- Light
- Dark
- System

Store the non-sensitive preference in localStorage under:

`passora-theme`

Never store authentication tokens alongside theme preferences.

For users without a stored preference, default to System. Where a deliberate dark-first marketing presentation is desired, design the hero so it looks cinematic in both system themes rather than silently overriding a user's operating-system choice.

---

# 4. COLOR SYSTEM

Implement semantic design tokens rather than hardcoding colors across components.

## 4.1 Dark theme

| Token | Value | Purpose |
|---|---|---|
| Background | `#090A10` | Overall application canvas |
| Surface | `#141620` | Cards, panels |
| Elevated surface | `#1D202C` | Menus, dialogs, focused panels |
| Hover surface | `#262938` | Interactive hover backgrounds |
| Primary text | `#F4F4F5` | Headings and body text |
| Secondary text | `#B3B6C4` | Supporting information |
| Muted text | `#9297A8` | Less prominent details |
| Border | `#303342` | Surface separation |
| Primary accent | `#A78BFA` | Important links and controls |
| Primary hover | `#C4B5FD` | Interactive accent state |
| Accent surface | `#211832` | Selected filters and callouts |
| Success | `#4ADE80` | Confirmed states |
| Error | `#FDA4AF` | Destructive and error states |
| Warning | `#FBBF24` | Caution states |

## 4.2 Light theme

| Token | Value |
|---|---|
| Background | `#F8F9FC` |
| Surface | `#FFFFFF` |
| Elevated surface | `#FFFFFF` |
| Hover surface | `#F1F2F6` |
| Primary text | `#18181B` |
| Secondary text | `#52525B` |
| Muted text | `#71717A` |
| Border | `#E4E4E7` |
| Primary accent | `#6D28D9` |
| Primary hover | `#5B21B6` |
| Accent surface | `#F5F3FF` |
| Success | `#15803D` |
| Error | `#B91C1C` |
| Warning | `#92400E` |

Additional semantic tokens should be defined for:

- Input border.
- Input background.
- Focus ring.
- Disabled background.
- Disabled foreground.
- Skeleton surface.
- Overlay backdrop.
- Success subtle background.
- Danger subtle background.
- Warning subtle background.

Derive their actual values from the corresponding theme, maintaining accessible contrast.

## 4.3 Accent usage

Purple is Passora's primary brand accent.

Use it selectively for:

- Primary buttons.
- Active navigation states.
- Selected category filters.
- Focus indicators.
- Important links.
- Small decorative accents.

Do not make every card purple.

Do not add a glow to every interactive element.

For standard actions, prefer solid surfaces and clear contrast.

## 4.4 Background depth

The overall dark background should be nearly black, not flat pure black.

Create depth using:

- Slightly different surface tones.
- Thin borders.
- Restrained shadows.
- Occasional large atmospheric gradients.
- Event images.

Use strong gradients primarily in hero sections and large promotional areas.

---

# 5. TYPOGRAPHY

## 5.1 Font strategy

Use Inter or an equivalent high-quality sans-serif for functional UI.

Optionally introduce a distinctive display font for major marketing headlines, but only if it genuinely improves the design and loading performance.

Do not use decorative display fonts in forms, tables, or booking panels.

## 5.2 Typography scale

| Element | Desktop size | Mobile size |
|---|---|---|
| Landing hero title | 64–72px | 38–44px |
| Major page heading | 40–48px | 30–34px |
| Section heading | 28–32px | 24–26px |
| Event detail title | 40–48px | 30–36px |
| Event card title | 18–20px | 18px |
| Body text | 15–16px | 15–16px |
| Supporting text | 13–14px | 13–14px |
| Metadata | 12–13px | 12–13px |

Use typography to establish hierarchy, not to fill space.

Recommended letter spacing:

- Large headlines: slightly tightened.
- Section headings: neutral to slightly tightened.
- Small uppercase labels: moderately increased tracking.
- Body text: normal.

Recommended line heights:

- Large headlines: 1.05–1.15.
- Section headings: 1.15–1.25.
- Body text: 1.5–1.65.

Avoid overusing uppercase text.

---

# 6. GLOBAL LAYOUT SYSTEM

## 6.1 Content width

Use:

- Main content max-width: 1280px.
- Wide dashboard content max-width: approximately 1440px.
- Standard page horizontal padding: 24px desktop.
- Tablet padding: 20px.
- Mobile padding: 16px.

Do not create full-width text sections stretching across very large screens.

## 6.2 Spacing system

Use a consistent 4px-based spacing scale.

Important spacing values:

- 4px.
- 8px.
- 12px.
- 16px.
- 20px.
- 24px.
- 32px.
- 40px.
- 48px.
- 64px.
- 80px.
- 96px.

Use generous section separation, but keep related content close together.

## 6.3 Border radius

- Small inputs/chips: 8–10px.
- Buttons: 10–12px.
- Cards: 14–16px.
- Large featured cards: 20–24px.
- Dialogs: 16–20px.
- Hero panels: 24px.

Avoid mixing unrelated radius sizes across the interface.

## 6.4 Shadows

Dark theme:

- Prefer borders and layered surfaces over heavy shadows.
- Use limited soft shadow on menus and dialogs.

Light theme:

- Use subtle shadows on elevated components.
- Avoid large gray shadows behind every card.

## 6.5 Responsive breakpoints

Use the project's existing Tailwind breakpoints where possible.

Mandatory viewport verification:

- 320px: narrow-phone safety check.
- 375px: standard mobile.
- 481px: intermediate mobile width.
- 768px: tablet.
- 1024px: compact desktop.
- 1440px: desktop.
- 1920px: wide desktop visual sanity check.

There must be no unintended page-level horizontal overflow.

Data tables may scroll horizontally inside a clearly bounded container.

---

# 7. MAIN NAVIGATION SYSTEM

## 7.1 Desktop navigation

Height: approximately 72px.

Structure:

`[Passora Logo] [Explore Events] [My Bookings] [Admin, if authorized] ... [Theme Toggle] [Account Menu]`

For guests:

`[Passora Logo] [Explore Events] ... [Theme Toggle] [Login] [Register]`

Use a centered content container.

Header appearance:

- Semi-opaque surface.
- Thin bottom border.
- Optional backdrop blur when supported.
- Sticky at the top.
- Stable positioning during scroll.
- High text contrast.

The header should not compete visually with the hero.

## 7.2 Logo

Create a simple, original Passora logo treatment.

Direction:

- Clean wordmark.
- Optional ticket-shaped or abstract event-inspired symbol.
- Small violet brand accent.
- Legible in both themes.

Do not use an unrelated stock icon as the permanent identity.

## 7.3 Navigation interactions

Active links must be visually distinct.

Use:

- Text weight.
- Subtle accent underline or rounded active background.
- `aria-current="page"` where appropriate.

Hover states should be understated.

Avoid springy or bouncing navigation animations.

## 7.4 Mobile navigation

At widths below the desktop navigation breakpoint:

Header:

`[Menu Icon] [Passora Logo] [Theme Toggle] [Account Control]`

Use a menu button that opens a mobile drawer.

Drawer requirements:

- Clear navigation links.
- User/account section.
- Sign-out option when authenticated.
- Proper focus management.
- Escape closes the drawer.
- Focus returns to the trigger.
- Correct `aria-expanded` state.
- Background interaction prevented while modal drawer is open, where appropriate.
- No viewport overflow.
- Comfortable touch targets of at least 44px.

Do not duplicate unnecessary navigation bars.

Avoid fixed bottom navigation unless actual browser testing shows a substantial usability improvement.

---

# 8. LANDING PAGE — CINEMATIC EXPERIENCE

Route: `/`

The landing page should receive the strongest visual redesign.

Its objective is to make the visitor immediately understand:

1. Passora helps discover events.
2. The platform offers concerts, conferences, sports, and theatre.
3. Booking is straightforward.
4. Event discovery is the primary next action.

## 8.1 Desktop layout

Recommended conceptual layout:

    ┌──────────────────────────────────────────────────────────┐
    │ PASSORA        Explore   My Bookings    Theme   Account   │
    ├──────────────────────────────────────────────────────────┤
    │                                                          │
    │     CINEMATIC HERO                                       │
    │                                                          │
    │     Discover moments        Event imagery /              │
    │     worth remembering.      atmospheric visual           │
    │                                                          │
    │     Supporting text                                      │
    │                                                          │
    │     [ Explore Events ]                                    │
    │                                                          │
    ├──────────────────────────────────────────────────────────┤
    │                                                          │
    │     Explore by category                                  │
    │     [Concert] [Conference] [Sports] [Theatre]             │
    │                                                          │
    ├──────────────────────────────────────────────────────────┤
    │                                                          │
    │     Upcoming experiences                                 │
    │     [Event Card] [Event Card] [Event Card]                 │
    │                                                          │
    ├──────────────────────────────────────────────────────────┤
    │                                                          │
    │     How Passora works                                    │
    │     [Discover] [Reserve] [Manage]                         │
    │                                                          │
    ├──────────────────────────────────────────────────────────┤
    │     Footer                                               │
    └──────────────────────────────────────────────────────────┘

## 8.2 Hero proportions

Desktop:

- Minimum height approximately 560px.
- Vertical padding approximately 80–100px.
- Text column approximately 50–55%.
- Decorative/photo column approximately 45–50%.

Tablet:

- Reduce headline size.
- Allow imagery behind or below text.
- Ensure text remains readable.

Mobile:

- Stack content vertically.
- Place headline and primary CTA first.
- Use a shorter decorative region.
- Avoid pushing the primary action far below the fold.
- Limit hero height to what the content actually needs.

## 8.3 Hero content

Suggested text:

Eyebrow:

`DISCOVER WHAT'S NEXT`

Headline:

`The moments you don't want to miss.`

Description:

`Explore unforgettable concerts, inspiring conferences, thrilling sports, and captivating performances—all in one place.`

Primary CTA:

`Explore Events`

Optional secondary CTA:

`How It Works`

Only include the secondary CTA if it navigates to a real corresponding section.

Do not add fabricated attendance totals, fake customer reviews, or unsupported claims.

## 8.4 Visual composition

Use a layered arrangement:

**Layer 1:** Dark atmospheric base gradient.

**Layer 2:** Canvas 2D background effects.

**Layer 3:** One strong event-related image or a restrained group of existing event photographs.

**Layer 4:** Optional soft overlay to balance contrast.

**Layer 5:** Headline, description and buttons.

Hero imagery must come from the existing licensed/demo image collection or other appropriately licensed assets.

Do not place essential information inside Canvas.

---

# 9. CANVAS 2D — CINEMATIC BACKGROUND

Component name:

`HeroAtmosphereCanvas.tsx`

This is an original decorative animation intended to create the feeling of an illuminated theatre, concert venue, or cinema lobby.

The animation must be subtle enough that the hero remains readable and the page feels professional.

## 9.1 Recommended visual effect

Create a scene combining:

- A deep indigo background.
- Two or three large, softly blended violet/blue light regions.
- Small, slow-moving particles resembling dust illuminated by stage lights.
- One or two wide, faint spotlight-like gradients.
- Very subtle parallax on pointer movement.
- Low-amplitude light intensity changes.

The effect must feel atmospheric rather than game-like.

## 9.2 Particle behavior

Desktop:

- Approximately 30–45 particles.
- Small radii, around 0.8–2px.
- Low opacity.
- Slow movement.
- Mixed directions.
- Long, smooth trajectories.

Mobile:

- Approximately 12–20 particles.
- Reduced movement.
- No pointer-based parallax.

Do not create hundreds of particles.

Avoid frequent particle creation and deletion.

Reuse particle objects where practical.

## 9.3 Animation architecture

Use native Canvas 2D.

Suggested React component structure:

- `HeroAtmosphereCanvas.tsx`
- `useReducedMotion.ts`
- `canvas-particles.ts`
- `canvas-renderer.ts`

Only create helper files where they actually improve code organization.

The animation lifecycle must:

1. Initialize after mount.
2. Read container dimensions.
3. Observe container resizing.
4. Configure canvas resolution using device-pixel ratio, capped at 2.
5. Start animation through `requestAnimationFrame`.
6. Update particle positions.
7. Render the scene.
8. Pause when the document is hidden.
9. Stop on unmount.
10. Remove all event listeners and observers.

Use bounded frame timing to prevent large visual jumps after tab inactivity.

## 9.4 Reduced motion

If `prefers-reduced-motion: reduce` is active:

- Do not continuously animate the Canvas.
- Display a static gradient/background.
- Disable parallax.
- Maintain the same content hierarchy.

If Canvas is unsupported:

- Use the static CSS background.
- Keep the landing page fully functional.

## 9.5 Accessibility

The Canvas must be:

- `aria-hidden="true"`.
- Decorative only.
- `pointer-events: none`.
- Positioned behind content.
- Absent from keyboard focus order.

All CTA buttons and links must exist in ordinary semantic HTML.

## 9.6 Performance constraints

Do not add Three.js, React Three Fiber, WebGL shaders, GSAP, or Framer Motion for this effect without explicit approval.

Canvas 2D is the selected implementation.

Performance objectives:

- Smooth animation on ordinary desktop hardware.
- Reduced work on mobile devices.
- No measurable interference with form interactions.
- No continuous rerendering of the React component tree.
- No layout shift during Canvas initialization.

Use refs and Canvas drawing for animation state rather than React state updates every frame.

Provide a CSS gradient fallback at all times.

---

# 10. CATEGORY DISCOVERY SECTION

Route: `/`, below the hero.

Section title:

`Find your kind of experience`

Subtitle:

`From live performances to inspiring conversations, discover what moves you.`

Supported categories:

- Concerts.
- Conferences.
- Sports.
- Theatre.

Do not add a Movies category until the backend and product scope explicitly support it.

## 10.1 Card layout

Desktop:

Four cards in one row.

Tablet:

Two columns.

Mobile:

Two columns if readable; otherwise one column on narrow screens.

Category cards should use:

- Relevant background imagery.
- Subtle dark gradient overlays.
- Category title.
- Small descriptive subtitle.
- Directional arrow/icon.

Example descriptions:

Concerts:

`Feel every beat.`

Conferences:

`Connect with new ideas.`

Sports:

`Experience the energy.`

Theatre:

`Stories come alive.`

## 10.2 Interaction

Hover:

- Scale image slightly, approximately 1.02–1.04.
- Increase overlay contrast subtly.
- Move directional icon a few pixels.

Keyboard focus:

- Show visible focus outline.
- No motion required for usability.

Click:

Navigate to `/events?category=CONCERT`, `/events?category=CONFERENCE`, `/events?category=SPORTS`, or `/events?category=THEATRE`.

**Implementation correction:** Ensure these URLs use the actual uppercase backend enum values, not display-case labels.

---

# 11. FEATURED AND UPCOMING EVENTS

## 11.1 Purpose

Display a small curated view of upcoming Passora events.

Use actual event data from the existing backend.

Do not invent featured-event API responses or hardcode fake availability.

If the current API requires authentication for event listing, do not silently bypass authentication. Either show a static category preview with a clear Explore CTA or implement separately approved public discovery endpoints.

## 11.2 Layout

Desktop:

Three cards per row.

Extra-wide screens:

Optionally four per row if the resulting card widths remain comfortable.

Tablet:

Two cards.

Mobile:

One card.

## 11.3 Visual hierarchy

Each featured card:

1. Event image.
2. Category label.
3. Event title.
4. Short description.
5. Date/time.
6. Venue.
7. Ticket price.
8. Availability.
9. View Event action.

Use a consistent image aspect ratio of 16:9.

---

# 12. EVENT DISCOVERY PAGE

Route: `/events`

This page should function as the main event marketplace/discovery interface.

## 12.1 Desktop structure

    ┌──────────────────────────────────────────────────────────┐
    │ Header                                                   │
    ├──────────────────────────────────────────────────────────┤
    │ Explore experiences                                      │
    │ Find events worth attending                              │
    │                                                          │
    │ [ Search events........................... ] [ Search ]  │
    │                                                          │
    │ [All] [Concert] [Conference] [Sports] [Theatre]            │
    │                                                          │
    │ [Advanced Filters] [Clear filters]                       │
    │                                                          │
    │ [Event]          [Event]          [Event]                 │
    │ [Event]          [Event]          [Event]                 │
    │                                                          │
    └──────────────────────────────────────────────────────────┘

## 12.2 Search interface

Search should be highly visible but not oversized.

Desktop:

- Large input within content width.
- Search icon.
- Descriptive placeholder.
- Search button.

Mobile:

- Input occupies full width.
- Search action remains accessible.
- Advanced filters use a clearly labeled toggle or drawer.

Do not change the existing server-side search semantics.

## 12.3 Category filters

Use horizontal rounded chips.

Selected:

- Accent-subtle background.
- High-contrast accent text.
- Clear selected state.

Unselected:

- Neutral surface.
- Visible border.
- High-contrast text.

On mobile, allow horizontal scrolling within the chip row.

Do not create page-level horizontal overflow.

## 12.4 Advanced filters

Existing fields:

- Venue.
- Start date.
- End date.
- Minimum price.
- Maximum price.
- Category.

Recommended desktop behavior:

Expandable filter panel below search.

Recommended mobile behavior:

Collapsible panel or accessible sheet.

Show:

- Active filter count.
- Apply Filters.
- Clear All.

Preserve filter state in the URL.

Validate dates and prices before submitting.

Keep existing backend validation authoritative.

## 12.5 Results state

Support:

- Loading skeletons.
- Successfully loaded results.
- Empty result set.
- Filtered empty result.
- API failure.
- Retry action where appropriate.

Do not show a generic blank page while data loads.

Do not fabricate events during failed requests.

---

# 13. PREMIUM EVENT CARD DESIGN

Create one shared card style used consistently throughout customer-facing discovery.

Component:

`EventCard.tsx`

## 13.1 Card anatomy

    ┌────────────────────────────────────┐
    │                                    │
    │           EVENT PHOTO              │
    │                                    │
    │   [CATEGORY]           [DEMO]      │
    ├────────────────────────────────────┤
    │ Event Title                        │
    │ Brief event description            │
    │                                    │
    │ Date and time                      │
    │ Venue                              │
    │                                    │
    │ ₹ Ticket Price                     │
    │ Available seats                    │
    │                                    │
    │ [ View Event                 → ]   │
    └────────────────────────────────────┘

## 13.2 Dimensions

Recommended:

- Image ratio: 16:9.
- Card radius: 16px.
- Content padding: 20–24px.
- Border: 1px semantic border.
- Consistent card heights within grid rows.

Do not force large fixed heights that truncate important content.

## 13.3 Images

Use existing event image metadata.

Requirements:

- Proper image aspect ratio.
- `object-fit: cover`.
- Stable container dimensions.
- Lazy-load images below the fold.
- Show image fallback on failure.
- Preserve accessible alternative text.
- Preserve source attribution where required.

Do not add unnecessary darkening to already dark photographs.

## 13.4 Content hierarchy

Event title:

- Semibold.
- Approximately 18–20px.
- Maximum two lines where practical.

Description:

- Two or three lines.
- Secondary text.
- Ellipsis for long descriptions.

Metadata:

- Small Lucide icon.
- Clear textual label/values.
- Consistent spacing.

Price:

- Visually prominent.
- INR formatting.
- Never show inaccurate discounts or offers.

Availability:

- Available.
- Sold out.
- Started, where relevant.

## 13.5 Status badges

Use semantic appearances.

Examples:

- Concert.
- Conference.
- Sports.
- Theatre.
- Demo event.
- Sold out.
- Started.

Demo labels must remain clearly visible.

Avoid relying on colors alone.

## 13.6 Hover behavior

On pointer hover:

- Very small image zoom.
- Slight border emphasis.
- Optional subtle card elevation.

Do not tilt cards in 3D.

Do not apply intense glow effects.

Do not move entire cards enough to disrupt grid alignment.

## 13.7 Action

Use `View Event` as the default card action.

Sold-out events may remain viewable.

Do not imply ticket availability when none exists.

Keep card navigation keyboard-accessible.

---

# 14. EVENT DETAIL PAGE

Route: `/events/:eventId`

The event detail page is one of the most important conversion screens.

It must balance emotional presentation with clear reservation controls.

## 14.1 Desktop layout

    ┌──────────────────────────────────────────────────────────┐
    │ Header                                                   │
    ├──────────────────────────────────────────────────────────┤
    │ Back to events                                           │
    │                                                          │
    │ ┌──────────────────────────────┐ ┌───────────────────┐   │
    │ │                              │ │ Ticket price      │   │
    │ │     LARGE EVENT IMAGE        │ │ ₹ XXXX            │   │
    │ │                              │ │                   │   │
    │ └──────────────────────────────┘ │ Available seats   │   │
    │                                  │                   │   │
    │ Event title                      │ Quantity [-] 1 [+]│   │
    │ Date and venue                   │                   │   │
    │                                  │ Estimated total   │   │
    │ About this event                 │ ₹ XXXX            │   │
    │ Full description                 │                   │   │
    │                                  │ [Reserve Tickets] │   │
    │                                  └───────────────────┘   │
    └──────────────────────────────────────────────────────────┘

## 14.2 Proportions

Desktop:

- Main content: approximately 65–70%.
- Reservation panel: approximately 30–35%.
- Gap: 24–32px.

Reservation panel:

- Width approximately 340–380px.
- Sticky within its content column when space permits.
- Sticky offset accounts for header height.

## 14.3 Main image

Use the event banner image if provided.

Fallback to card image.

Display a stable image container.

Show photo source attribution as already implemented.

Do not hide the fictional-demo disclosure behind the image.

## 14.4 Event information

Order:

1. Back navigation.
2. Event category.
3. Demo label if applicable.
4. Event name.
5. Date and time.
6. Venue.
7. Description.
8. Other existing metadata.

Avoid inventing organizers, schedules, performers, ratings or amenities.

## 14.5 Reservation card

The booking panel must display:

- Ticket price per ticket.
- Available inventory.
- Quantity selector.
- Estimated total.
- Reservation button.
- Meaningful validation errors.

Visual direction:

- Elevated neutral surface.
- Clear border.
- Distinct heading/price hierarchy.
- Calm spacing.
- One dominant action.

## 14.6 Quantity selector

Preserve the existing:

- Minus button.
- Numeric input.
- Plus button.

Rules:

- Minimum 1.
- Maximum available seats.
- Disable invalid actions.
- Support keyboard input.
- Show inline validation.
- Disable submission when sold out, started or pending.

## 14.7 Price calculation

Display the estimated price using the existing exact monetary formatting logic.

Do not introduce floating-point rounding errors.

Backend remains authoritative.

## 14.8 Inventory conflict handling

If availability changes between selection and submission:

- Show the backend error.
- Refresh event inventory.
- Update the supported quantity range.
- Avoid falsely displaying booking success.

Do not automatically create a second booking.

## 14.9 Mobile behavior

Stack:

1. Event image.
2. Event title and metadata.
3. Description.
4. Booking panel.

A sticky mobile booking CTA is optional only if it does not duplicate the actual submission action or create accessibility issues.

Do not implement two independent quantity controls.

---

# 15. LOGIN AND REGISTRATION

Routes:

- `/login`
- `/register`

Use premium but restrained layouts.

The form must remain the focus.

## 15.1 Desktop composition

Recommended:

    ┌───────────────────────────────────────────────┐
    │                 Header                        │
    ├─────────────────────┬─────────────────────────┤
    │                     │                         │
    │ Atmospheric image   │      Login form         │
    │ / brand illustration│                         │
    │                     │      Email              │
    │ Passora message     │      Password           │
    │                     │                         │
    │                     │      [ Log In ]         │
    │                     │                         │
    └─────────────────────┴─────────────────────────┘

Use decorative images or gradients on the left and a centered form on the right.

## 15.2 Mobile

Hide the large decorative panel.

Center the form within a readable content column.

No horizontal overflow.

Inputs and buttons should remain comfortable on small screens.

## 15.3 Functional requirements

Preserve:

- Existing password length policy.
- Email normalization.
- Registration validation.
- Confirm-password validation.
- Login error handling.
- JWT in-memory storage policy.
- Login redirect behavior.
- Existing accessibility semantics.

No decorative animation behind form text fields.

## 15.4 Form styling

Inputs:

- Approximately 44–48px minimum height.
- Neutral surface.
- Clearly visible label.
- Descriptive validation state.
- Strong focus ring.

Buttons:

- Approximately 44–48px minimum height.
- Clear primary action.
- Pending/disabled state.

Errors:

- Clear text.
- Not color-only.
- Positioned close to related fields.

---

# 16. MY BOOKINGS PAGE

Route: `/my-bookings`

Redesign this page as a refined personal reservation dashboard.

## 16.1 Page hierarchy

Heading:

`My Bookings`

Description:

`Your upcoming experiences and reservation history.`

Optional visual status tabs:

- Upcoming.
- Past.
- Cancelled.

Tabs must reflect existing data; do not remove any records from the overall accessible history.

## 16.2 Booking card

Use a horizontal ticket-inspired card.

Desktop:

    ┌───────────────────────────────────────────────────┐
    │ PHOTO │ Event Title                              │
    │       │ Date • Venue                             │
    │       │ Tickets: 2                               │
    │       │ Total: ₹XXXX                             │
    │       │ Status: Confirmed                        │
    │       │                         [ View / Cancel ] │
    └───────────────────────────────────────────────────┘

Mobile:

Stack image, information, status, and actions.

The ticket metaphor should be visual only.

Do not create QR codes or scanning functionality.

## 16.3 Booking information

Preserve:

- Event details.
- Booking identifier.
- Ticket quantity.
- Price snapshot.
- Total price.
- Booking date.
- Confirmation/cancellation status.
- Cancellation eligibility.

Use recorded booking values, not current event prices.

## 16.4 Cancellation

Maintain the existing confirmation dialog.

Preserve:

- Escape behavior.
- Focus trap.
- Focus restoration.
- Ownership restrictions.
- Timing eligibility.
- Duplicate cancellation protection.
- Inventory restoration.
- Error feedback.

Do not replace the confirmation dialog with an unreviewed animation or one-click destructive action.

---

# 17. ADMINISTRATOR DASHBOARD

Routes:

- `/admin/events`
- `/admin/events/new`
- `/admin/events/:eventId/edit`

The admin interface must have a separate visual personality within the same design system.

**Admin design principle: operational clarity over cinematic decoration.**

Do not render animated Canvas backgrounds inside admin pages.

## 17.1 Desktop shell

    ┌───────────────────┬────────────────────────────────────┐
    │                   │                                    │
    │ PASSORA           │ Header / Context / Account         │
    │                   │                                    │
    │ Management        ├────────────────────────────────────┤
    │                   │                                    │
    │ [Manage Events]   │ Events                             │
    │ [Create Event]    │                                    │
    │                   │ [Search] [Filter] [Create]         │
    │                   │                                    │
    │                   │ Event management table             │
    │                   │                                    │
    │                   │                                    │
    │                   │                                    │
    └───────────────────┴────────────────────────────────────┘

## 17.2 Sidebar

Desktop width:

Approximately 240–256px.

Appearance:

- Fixed visual column within the admin layout.
- Neutral elevated surface.
- Subtle separating border.
- Logo/brand at top.
- Clear navigation groups.
- Icons plus labels.
- Active-item background.
- Visible keyboard focus.
- Theme and account access.

Do not add fake navigation to unimplemented pages.

## 17.3 Mobile admin layout

At smaller widths:

- Replace sidebar with an accessible drawer or compact admin navigation.
- Keep current task context visible.
- Prevent horizontal page overflow.
- Do not wrap navigation buttons into overlapping rows.

Retain the previously tested responsive navigation behavior.

## 17.4 Event-management workspace

Header:

`Manage Events`

Supporting text:

`Create, update, and manage your event catalogue.`

Primary action:

`Create Event`

Table columns should reflect the fields currently available:

- Event.
- Category.
- Date.
- Ticket price.
- Total capacity.
- Available seats.
- Status.
- Actions.

Responsive behavior:

- Desktop: structured table.
- Tablet: scrollable table container or compact layout.
- Mobile: card-based listing if practical.

Avoid an oversized dashboard with mostly empty metrics.

## 17.5 Table styling

- Clear header background.
- Comfortable row height.
- Visible row separators.
- Subtle hover highlight.
- Consistent right-alignment for numeric values.
- Compact status badges.
- Accessible action menus.

Do not use many different background colors within the same table.

## 17.6 Administrative actions

Existing actions:

- Create event.
- Edit event.
- Add seats.
- Archive event.

Maintain original authorization and inventory restrictions.

Dangerous actions must retain confirmation.

Do not introduce direct capacity editing that bypasses existing server safeguards.

---

# 18. ADMIN EVENT FORMS

Use a shared create/edit form design.

## 18.1 Desktop form

Recommended layout:

Two columns for related fields.

Example:

    ┌─────────────────────────────────────────────┐
    │ Event Information                           │
    │                                             │
    │ Event Name                                  │
    │ [........................................]  │
    │                                             │
    │ Event Code          Category                │
    │ [...............]   [...................]   │
    │                                             │
    │ Venue               Start Date / Time       │
    │ [...............]   [...................]   │
    │                                             │
    │ Ticket Price        Available Seats         │
    │ [...............]   [...................]   │
    │                                             │
    │ Event Description                           │
    │ [........................................]  │
    │                                             │
    │ Image URL / Preview                         │
    │ [........................................]  │
    │                                             │
    │ [ Cancel ]                  [ Save Event ]  │
    └─────────────────────────────────────────────┘

Field availability must reflect current backend contracts and the distinction between create and update operations.

## 18.2 Mobile

Use a single column.

Maintain logical tab order.

Buttons should be visible and easy to activate.

## 18.3 Image preview

If an image URL is provided:

- Display a preview.
- Preserve the image fallback.
- Show validation errors appropriately.
- Retain attribution fields where required.

Do not fetch unrelated third-party images automatically.

## 18.4 Error handling

Use field-level messages.

Show a meaningful form-level error when necessary.

Never silently discard a rejected admin operation.

---

# 19. BUTTONS AND INTERACTIVE CONTROLS

Create a consistent component system.

## 19.1 Button variants

Required variants:

- Primary.
- Secondary.
- Outline.
- Ghost.
- Destructive.

Required states:

- Default.
- Hover.
- Focus.
- Active.
- Disabled.
- Loading.

## 19.2 Button geometry

Default height:

44–48px.

Compact buttons:

Approximately 36–40px, provided interactive target accessibility remains acceptable.

Border radius:

10–12px.

Do not introduce excessive rounding or pill shapes for every button.

## 19.3 Primary CTA

Dark theme:

Use an appropriately contrasted violet brand treatment.

Light theme:

Use the stronger existing purple brand color.

Text must remain readable.

## 19.4 Icon behavior

Use the project's existing Lucide library.

Icons should:

- Be visually consistent.
- Have standard sizes.
- Support rather than replace text labels.
- Be hidden from assistive technology when purely decorative.

Do not introduce multiple new icon libraries.

---

# 20. DIALOGS, DROPDOWNS AND TOASTS

Use the existing dialog primitives wherever practical.

## 20.1 Dialog appearance

- Elevated surface.
- Backdrop overlay.
- Soft border.
- Radius approximately 16–20px.
- Clear heading.
- Short explanatory text.
- Explicit actions.

## 20.2 Behavioral guarantees

All modal dialogs must:

- Receive focus appropriately.
- Trap focus when modal.
- Close with Escape unless a genuinely non-dismissible operation requires otherwise.
- Restore focus when closed.
- Prevent accidental background interaction.
- Avoid focus loss after loading or error states.

## 20.3 Toasts

Use toasts for non-critical operation feedback.

Examples:

- Booking completed.
- Event updated.
- Seats added.

Never use a toast as the only presentation of a critical form error.

---

# 21. LOADING, EMPTY AND ERROR STATES

Every data-driven page needs complete states.

## 21.1 Loading

Prefer skeletons aligned with the final content geometry.

Avoid large centered spinners for entire pages when the eventual layout is known.

## 21.2 Empty events

Message:

`No events found`

Supporting text:

`Try changing your search or filters.`

Action:

`Clear Filters`

Only show the action when filters are active.

## 21.3 Empty bookings

Message:

`No bookings yet`

Supporting text:

`Your reservations will appear here once you book an event.`

Action:

`Explore Events`

## 21.4 Network errors

Use a visible error message and retry option where safe.

Never substitute demo data when a real API request fails.

## 21.5 Image failure

Keep the card geometry stable.

Show an appropriate category icon or gradient fallback.

Do not display broken-image icons.

---

# 22. RESPONSIVE BEHAVIOR

## 22.1 Mobile-first implementation

Create the simplest readable mobile layout first.

Then expand into tablet and desktop compositions.

## 22.2 Desktop

- Full navigation.
- Multi-column event discovery.
- Side-by-side event detail and booking panel.
- Fixed admin sidebar.
- Roomier content spacing.

## 22.3 Tablet

- Reduced header links if necessary.
- Two-column event grid.
- Stacked or compact booking layout.
- Collapsible admin sidebar.

## 22.4 Mobile

- Drawer navigation.
- Single-column event list.
- Full-width readable form controls.
- Stacked event-detail content.
- Booking summary positioned clearly.
- Admin actions remain reachable without overlaps.

## 22.5 Verification targets

Test:

- Navigation open/close.
- Event cards.
- Filters.
- Event detail.
- Quantity selection.
- Confirmation dialog.
- Login/register.
- My Bookings.
- Admin tables.
- Admin event forms.

At 320px, 375px, 481px, 768px, 1024px, and 1440px.

---

# 23. ACCESSIBILITY REQUIREMENTS

The redesign must retain or improve current accessibility.

Minimum requirements:

- Semantic HTML.
- Proper heading hierarchy.
- Visible keyboard focus.
- Accessible form labels.
- Descriptive error messages.
- Keyboard-operable navigation.
- Accessible dialogs.
- Sufficient text/background contrast.
- Non-color status indicators.
- Meaningful image alternative text.
- Decorative Canvas excluded from accessibility tree.
- Reduced-motion support.
- Touch-friendly controls.

Aim for WCAG 2.2 AA fundamentals.

Do not claim full compliance without an actual audit.

Test with keyboard navigation and automated accessibility checks.

Manual screen-reader review is optional and outside the approved assessment
scope (owner decision 2026-12-13); automated axe scans, keyboard navigation and
focus management are the recorded accessibility evidence.

---

# 24. PERFORMANCE AND ASSET STRATEGY

## 24.1 Dependencies

Prefer existing libraries.

Current stack:

- React 19.
- TypeScript.
- Tailwind CSS 4.
- React Router.
- TanStack Query.
- Lucide.
- Existing form/testing dependencies.

Do not upgrade Vite, Vitest, Node.js, or unrelated packages merely to implement visual changes.

Preserve the project's approved Node.js 20.17.0 baseline.

Any necessary dependency change requires compatibility review.

## 24.2 Image performance

- Reserve image dimensions.
- Use appropriate sizes.
- Lazy-load below-the-fold media.
- Avoid unnecessarily large full-resolution downloads.
- Keep fallbacks.
- Maintain attribution.

## 24.3 Canvas performance

- Render only in the hero.
- Avoid React rerenders per frame.
- Cap resolution and particle count.
- Pause when not visible.
- Respect reduced motion.
- Release resources on unmount.

## 24.4 Motion

Use approximately 120–220ms for basic interface transitions.

Prefer opacity and transform animations.

Avoid large layout-affecting transitions.

No bouncing buttons, spinning backgrounds, or animated gradients behind every component.

---

# 25. EXISTING CODEBASE ALIGNMENT

Work from the actual current code, not from assumptions.

Important existing areas include:

- `frontend/src/styles/index.css`
- `frontend/src/components/layout/AppLayout.tsx`
- Existing Header and Footer components.
- `frontend/src/pages/LandingPage.tsx`
- `frontend/src/features/events/EventDiscoveryPage.tsx`
- `frontend/src/features/events/EventCard.tsx`
- Existing EventImage component.
- `frontend/src/features/bookings/EventDetailsPage.tsx`
- Existing MyBookings and BookingConfirmation components.
- Existing auth pages and providers.
- Existing admin layout, event table, and forms.
- `frontend/src/app/routes.tsx`

Before modifying a file:

1. Read it.
2. Identify its existing behavior and tests.
3. Determine the smallest maintainable modification.
4. Preserve existing API integration.
5. Add or update relevant tests.
6. Verify the result.

Do not replace the entire frontend with unrelated generated scaffolding.

---

# 26. IMPLEMENTATION WORKSTREAMS

Implement in the following sequence.

## UX-001 — Theme foundation

Scope:

- Semantic CSS variables.
- ThemeProvider.
- ThemeToggle.
- Light/Dark/System selection.
- Persistent preference.
- Operating-system theme updates.
- Safe initial theme application.
- Accessible component contrast.

Acceptance criteria:

- Both themes render correctly.
- Theme preference survives refresh.
- System mode follows system appearance.
- No meaningful flash of incorrect theme.
- No broken form states.
- Existing tests pass.

## UX-002 — Navigation and application shell

Scope:

- Desktop header.
- Mobile drawer.
- Account controls.
- Theme-toggle placement.
- Footer improvements.
- Administrator sidebar.
- Responsive admin navigation.

Acceptance criteria:

- No navigation regression.
- USER and ADMIN links remain permission-aware.
- Mobile menu works by keyboard.
- Dialog/focus behavior remains correct.
- No horizontal overflow.
- Screens work at target viewports.

## UX-003 — Landing page and Canvas

Scope:

- Cinematic hero layout.
- Original Canvas 2D atmosphere.
- Static fallback.
- Reduced motion.
- Category cards.
- Real-data-compatible featured section.
- Improved how-it-works section.

Acceptance criteria:

- CTA works.
- Canvas does not interfere with UI.
- No fake event metrics/data.
- Existing category links use valid values.
- No Canvas memory leaks.
- Reduced-motion behavior verified.

## UX-004 — Discovery and event cards

Scope:

- Event-card redesign.
- Search layout.
- Category filters.
- Advanced filters.
- Image display.
- Empty/loading/error states.

Acceptance criteria:

- Search behavior unchanged.
- Filters remain synchronized with URL.
- Real backend data is displayed.
- Demo-event labels are visible.
- Image failures recover gracefully.
- Responsive grids render correctly.

## UX-005 — Event details and booking

Scope:

- Event-detail layout.
- Banner image presentation.
- Reservation card.
- Quantity controls.
- Total price hierarchy.
- Inventory errors.
- Booking confirmation styling.

Acceptance criteria:

- Booking contract unchanged.
- Quantity limits enforced.
- Backend price remains authoritative.
- Sold-out/started events cannot be booked.
- Inventory conflicts handled.
- Confirmation works.

## UX-006 — Authentication and My Bookings

Scope:

- Login/register appearance.
- Form state styling.
- Booking history cards.
- Status hierarchy.
- Cancellation dialogs.
- Empty/error handling.

Acceptance criteria:

- Registration and login work.
- Validation remains correct.
- Existing authentication semantics preserved.
- Booking history complete.
- Cancellation confirmation accessible.
- No duplicate cancellation.

## UX-007 — Administrator workspace

Scope:

- Sidebar refinements.
- Management table.
- Filters and actions.
- Create/edit forms.
- Add-seats dialog.
- Archive confirmation.
- Dark/light styling.

Acceptance criteria:

- All admin journeys pass.
- Authorized roles unchanged.
- Inventory constraints preserved.
- Responsive admin layout works.
- Tables remain readable.

## UX-008 — Complete visual regression audit

Scope:

- All application routes.
- Both themes.
- Keyboard navigation.
- Reduced motion.
- Browser screenshots.
- Layout consistency.
- Mobile responsiveness.
- Canvas fallback.
- Test and CI verification.

Acceptance criteria:

- No P0 functional regression.
- All relevant tests pass.
- Build/lint/typecheck pass.
- Backend CI unaffected.
- No unexpected page overflow.
- No inaccessible dialogs.
- No incorrect demo labels or image attribution.
- Main workflows manually checked.
- Human approval obtained before merge.

---

# 27. QUALITY CHECKPOINTS

Do not redesign everything in one commit.

Each implementation task should include:

1. A focused objective.
2. Existing behavior analysis.
3. Relevant behavioral test where applicable.
4. Minimal implementation.
5. Verification.
6. Meaningful Git commits.
7. Concise progress update.

Use genuine Red–Green–Refactor for functional behavior changes.

Pure CSS/layout changes do not require artificial failing tests; verify them through visual regression and responsive checks.

## Required checks

Run the frontend's established commands for:

- Unit/integration tests.
- TypeScript.
- ESLint.
- Prettier.
- Production build.

Run backend regression checks when integrations or shared contracts are affected.

Verify CI before final merge.

Do not weaken assertions simply to pass tests.

---

# 28. FINAL DESIGN ACCEPTANCE CHECKLIST

## Brand and theme

- [ ] Dark theme implemented.
- [ ] Light theme preserved.
- [ ] System preference supported.
- [ ] Theme state persists.
- [ ] Semantic tokens used consistently.

## Global layout

- [ ] Header redesigned.
- [ ] Mobile navigation usable.
- [ ] Footer consistent.
- [ ] Admin sidebar functional.
- [ ] No page-level horizontal overflow.

## Landing

- [ ] Cinematic hero complete.
- [ ] Original Canvas 2D effect works.
- [ ] Static fallback works.
- [ ] Reduced motion respected.
- [ ] Category navigation works.
- [ ] Featured content uses valid data.

## Discovery

- [ ] Event images appear correctly.
- [ ] Search works.
- [ ] Filters work.
- [ ] Card hierarchy consistent.
- [ ] Loading/error/empty states complete.

## Booking

- [ ] Event detail layout complete.
- [ ] Quantity selection works.
- [ ] Total cost displayed correctly.
- [ ] Inventory conflicts handled.
- [ ] Confirmation remains accurate.

## Customer accounts

- [ ] Login works.
- [ ] Registration works.
- [ ] My Bookings works.
- [ ] Cancellation works.
- [ ] Auth/session semantics preserved.

## Administration

- [ ] Event creation works.
- [ ] Event editing works.
- [ ] Add-seats works.
- [ ] Event archival works.
- [ ] Role-based access preserved.

## Verification

- [ ] Frontend tests pass.
- [ ] TypeScript passes.
- [ ] ESLint passes.
- [ ] Formatting passes.
- [ ] Build passes.
- [ ] CI passes.
- [ ] Both themes visually reviewed.
- [ ] Mobile/tablet/desktop reviewed.
- [ ] Keyboard interactions reviewed.
- [ ] Existing accessibility behavior preserved.
- [ ] Human merge approval obtained.

---

# 29. DESIGN DECISION PRIORITY

When an implementation trade-off arises, use this order:

1. Functional correctness.
2. Security and authorization.
3. Accessibility.
4. Usability.
5. Responsive stability.
6. Performance.
7. Visual consistency.
8. Decorative effects.

A beautiful interface that breaks booking functionality is unacceptable.

A visually simple interface with reliable behavior is preferable to an elaborate but unstable one.

---

# 30. FINAL EXPECTED RESULT

The final Passora interface should communicate:

**Entertainment discovery without friction.**

The landing page creates excitement.

The discovery page makes events easy to explore.

The detail page makes ticket selection straightforward.

The booking process builds confidence.

The booking-history page makes reservations easy to manage.

The administrator interface makes complex operations predictable.

Dark mode provides an immersive cinematic identity.

Light mode remains polished, readable, and professional.

Canvas contributes atmosphere without distracting from content.

Every component feels like part of one coherent product.

The redesign succeeds only when it improves both visual quality and the actual user experience.

---

# 31. IMPLEMENTATION AUTHORIZATION BOUNDARIES

The agent is authorized to:

- Create an isolated feature branch.
- Modify frontend styling and layout components within this specification.
- Add shared theme and Canvas utilities.
- Write appropriate tests.
- Run local checks.
- Create meaningful development commits.
- Update task tracking.

The agent must obtain approval before:

- Changing backend contracts or schema.
- Adding a major frontend dependency.
- Introducing new product features.
- Merging into main.
- Deploying.
- Performing destructive operations.
- Rewriting Git history.

Maintain accurate AI attribution and conversation preservation requirements.

Do not regenerate planning documentation unrelated to the redesign.

**Implement, test, verify, and report.**