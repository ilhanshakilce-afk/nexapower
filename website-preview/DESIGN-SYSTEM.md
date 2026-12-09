# NexaPower Website Design System

## Purpose and design basis

This system guides electrical product buyers, procurement teams, facility managers, engineers, and civil-work project owners from their need to a useful next step. Those are **working personas inferred from the client brief**, not research-validated user profiles. Confirm their tasks, language, device use, procurement process, and trust needs through interviews and usability sessions before treating these assumptions as facts.

The visual direction is practical, calm and editorial: warm ivory surfaces, deep forest green for structure and trust, and restrained brass for highlights and calls to action. Color is used as a visual cue, not as the only way to communicate a state. The interface favors legibility, clear scope, real project evidence, and quote requests over decorative effects.

## Working personas and primary tasks

| Working persona | Main need | Primary action | Information that earns trust |
|---|---|---|---|
| Product buyer / store or procurement staff | Find a product by brand/model and request a quantity-based quote | Browse, search, filter, request a quote | Brand/model, key specifications, availability, warranty, delivery and clear quote status |
| Factory / facility manager | Assess electrical system capability and discuss project scope | Review a service, discuss scope | Voltage/capacity and work scope, process, safety, service area and relevant completed projects |
| Consulting / electrical engineer | Verify technical details, qualifications and documentation | Inspect specifications and evidence | Accurate drawings/specs, standards only when verified, test documents and technical contact |
| Tender / institutional procurement team | Review documented project experience and procurement eligibility | Review portfolio, request company documents | Verifiable client-approved work records and actual registrations; never imply endorsement |
| Civil works buyer | Arrange civil work supporting a substation or electrical project | Review civil scope, request a site discussion | Foundation/trench/room scope, location, sequence, site evidence and exclusions |

## Information architecture and screen patterns

Top navigation stays to the user's core choices: Home, Products, Electrical Services, Projects, Civil Works, About and Contact. Keep the quote/contact action visually distinct. Use a single primary action per content block; pair it with a quieter secondary action only when it supports a different task.

| Screen | Hierarchy, from first to last | Main interaction |
|---|---|---|
| Home | Business offer → two buyer paths (products / project services) → key categories → verified work proof → quote CTA | Browse products or discuss a project |
| Product category | Category title and short scope → search/filter/sort → product cards → buying/quote help | Search, filter, compare, request quote |
| Product detail | Product identity → price/availability status → core specs → use/fit notes → warranty/delivery → related items | Ask for exact model and quantity |
| Electrical service | Service scope → suitability → what's included → process/safety → relevant project proof → FAQ/contact | Describe project and request a discussion |
| Projects | Proof-led intro → project filters → project cards with role/date/location → detail records | Filter and inspect evidence |
| Civil works | Civil scope → how it supports electrical work → process → relevant project proof → enquiry | Share site location and scope |
| About | Verified business facts → capability and team → qualifications → project evidence → contact | Check credibility and reach the team |
| Contact / quote | Contact methods → enquiry type → fields matched to selected task → privacy/use note → submit state | Send a focused enquiry |

Do not fabricate testimonials, project metrics, licenses, certifications, stock, pricing, or government-client names. Label demo content clearly until replaced with client-approved facts.

## Visual tokens

The code tokens live in `styles.css`; use them instead of one-off colors and spacing values.

| Token | Value / rule | Use |
|---|---|---|
| Forest | `#193426` | Header, primary dark CTA, footer and strong text |
| Forest soft | `#254833` | Hover or supporting dark surfaces |
| Ivory | `#F6F3EB` | Soft page sections and backgrounds |
| Warm white | `#FFFDF8` | Main canvas and cards |
| Brass | `#BD985A` | Small accents and primary CTA background with dark text |
| Ink | `#22342A` | Main text |
| Muted | `#626D63` | Supporting text; keep sufficient contrast |
| Border | `#E4DFD2` | Dividers and input boundaries |
| Typography | Gotham Book / Medium / Bold | Body, navigation, forms, headings and UI labels |
| Content width | `1160px` max, `24px` mobile side gutter | Reading and layout measure |
| Spacing | 4px base; use 8, 12, 16, 24, 32, 48, 64, 88px steps | Consistent section rhythm |
| Shape | 8px controls, 16px cards; square/low-radius imagery | Reusable components |

Gotham is loaded from the local WOFF files. Confirm the font's redistribution and web embedding rights before public launch. Keep body copy at 16px or larger on small screens; use fluid heading sizes without clipping or forced line breaks that fail at zoom.

## Interaction and feedback

- Use 150–220ms transitions for color, opacity and small positional changes. Avoid animating layout dimensions or large image areas.
- Product filter and search changes must update the visible result count and an empty state. Keep selected filters visibly selected and keyboard operable.
- Buttons need distinct hover, focus-visible, pressed and disabled states. Do not rely on hover for essential actions.
- Forms need persistent labels, required-field guidance, field-level errors, a success state and a clear explanation of how submitted data will be used. The prototype form is not connected; do not present a fake success as a sent enquiry.
- The mobile menu must expose its expanded state, close after navigation, close on Escape, and return focus to its trigger when closed.
- Respect `prefers-reduced-motion`; keep all content and state changes understandable without animation.

## Accessibility target

Target **WCAG 2.2 AA** as an implementation goal; do not claim compliance until pages have been checked. Provide semantic landmarks and heading order, descriptive links, visible keyboard focus, labels and error associations, meaningful image alternatives, text contrast, and keyboard access to every control. Aim for 44×44px touch targets where practical. Never use color alone for categories, selected states, warnings, or status.

## Responsive behavior and performance

- Design mobile first at 320px and up; validate at narrow phones, tablet, laptop and wide desktop. No horizontal scrolling at 320px or 200% zoom.
- Product filters collapse into an accessible control on mobile; product cards keep clear names/specs/quote actions.
- Use responsive, compressed AVIF/WebP images with dimensions reserved to avoid layout shift. Lazy-load below-the-fold imagery; prioritize the actual hero image only.
- Avoid animation and libraries that delay the first useful content. Prefer CSS transitions and small vanilla JS interactions already present in the prototype.
- Suggested launch targets at the 75th percentile: LCP ≤2.5s, INP ≤200ms, CLS ≤0.1. Measure real-user data after launch; these are targets, not a present performance claim.

## Usability test plan

Run short task-based sessions with actual buyers from at least product procurement, electrical engineering/facility, and civil project roles. Ask participants to:

1. Find a named product and request a quote for a quantity.
2. Find out whether the company installs a transformer/substation and what the scope includes.
3. Locate a relevant completed project and identify the company's role in it.
4. Find civil support for a substation foundation or cable trench.
5. Submit an enquiry using keyboard only and recover from a form error.

Record task completion, time, wrong turns, unanswered trust questions and participant wording. Change one high-impact issue at a time, then repeat the task. Do not treat a visual preference vote as evidence that a task is easy.
