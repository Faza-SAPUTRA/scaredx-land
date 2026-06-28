# PROMPT AI BUILDER — ScaredX Footer Pages (16 pages)

```
SHARED CONTEXT — read before building this page:
This page belongs to the ScaredX website (an offensive security / penetration 
testing platform). Reuse the exact same design system already established on 
the homepage:
- Strict monochrome palette: background #050505, surfaces #0D0D0D/#141414, 
  primary text #FAFAFA, secondary text #8A8A8A, hairline borders #232323, 
  white glow for emphasis. No other colors anywhere.
- Display font for headlines, body sans for paragraphs, monospace font for 
  all technical content (logs, code, prices, status, dates, tags).
- Sharp corners, 2px border-radius max. Hairline dividers instead of boxed 
  card shadows wherever possible.
- Reuse the same top navigation bar and footer (4 columns: PRODUCT, SECURITY, 
  COMPANY, LEGAL) from the homepage exactly as-is.
- Motion: GSAP ScrollTrigger for scroll reveals, anime.js for micro-
  interactions (button hover scramble text, counters, toggle animations). 
  Easing should feel mechanical and precise (power3/expo), never bouncy or 
  elastic. Respect prefers-reduced-motion.
- Copy voice: plain, confident, technical English, no exclamation points, no 
  marketing fluff words ("supercharge," "seamless," "unlock"). Write like one 
  security engineer talking to another.
```

---

## PRODUCT

### 1. `/platform`

```
Build the "/platform" page for ScaredX, following SHARED CONTEXT above.

This is the product overview page — what a security lead reads before a 
sales call.

Sections:
1. Hero: monospace eyebrow "PLATFORM", headline "One platform, the whole 
   attack surface" with the same clip-path line-reveal animation as the 
   homepage hero (GSAP, staggered ~0.08s per line). One supporting sentence 
   below, muted gray, narrow max-width.
2. Capability row: 5 entries — "Continuous attack simulation," "Zero-day-aware 
   scanning," "Compliance-ready reporting," "API and CI/CD integration," 
   "Infrastructure-as-code scanning" — laid out as text rows separated by 
   hairline dividers (not cards), each with a bold label + one sentence. 
   Animate with ScrollTrigger stagger reveal (slide up + fade, 0.06s stagger) 
   as the row scrolls into view.
3. Live terminal panel: a large monospace terminal-style block showing scan 
   output typing in line-by-line via GSAP timeline when scrolled into view 
   (reuse the typing-effect pattern from the homepage capabilities section).
4. Closing CTA strip: one sentence + "Run a free scan" button with the same 
   anime.js text-scramble hover effect as the homepage primary button.

Reuse homepage nav and footer exactly.
```

### 2. `/integrations`

```
Build the "/integrations" page for ScaredX, following SHARED CONTEXT above.

Sections:
1. Hero: eyebrow "INTEGRATIONS", headline "Plug into the tools you already 
   run," supporting sentence.
2. A live filter/search input (hairline border, no fill, sharp corners) that 
   actually filters the list below by typed text — implement real client-side 
   filtering, not just a visual input.
3. Grouped integration list under plain text category headers: "CI/CD," 
   "Cloud," "Messaging & Alerts," "Ticketing." List items: GitHub Actions, 
   GitLab CI, AWS, Slack, PagerDuty, Jira — each as a row (name left, 
   one-line description middle, "Connect" ghost button right) separated by 
   hairline dividers. Names render in plain monospace text, no colored brand 
   logos.
4. On scroll, each group fades/slides in staggered via ScrollTrigger. On 
   hover, each row's "Connect" button does the same scramble-text effect used 
   elsewhere.

Reuse homepage nav and footer exactly.
```

### 3. `/pricing`

```
Build the standalone "/pricing" page for ScaredX, following SHARED CONTEXT 
above. This should be a fuller version of the homepage pricing section — 
reuse all of its existing logic, then extend it.

Sections:
1. Hero: eyebrow "PRICING," headline "Simple, transparent pricing."
2. The exact same working Monthly/Lifetime toggle from the homepage (re-renders 
   prices, digit-roll/odometer animation via anime.js on switch, "[ ONE-TIME ]" 
   tag appears on Lifetime).
3. Three tiers — Starter, Operator ("MOST DEPLOYED," elevated with white top 
   glow), Enterprise ("Contact us" always) — same hairline-separated layout 
   as homepage, monospace ">" bullet feature lists.
4. NEW: below the tiers, add a detailed comparison table — rows with hairline 
   dividers, comparing all three tiers across: scan targets, support SLA, 
   compliance reports included, API access, on-prem deployment option. Use 
   monospace checkmarks/dashes for yes/no/limited values, no color-coding 
   (white check, gray dash).
5. NEW: a pricing FAQ strip at the bottom reusing the "/faq/01" style 
   monospace index labels, same expand animation (GSAP height tween + 
   clip-path reveal) as homepage FAQ, covering 3-4 pricing-specific questions.

Reuse homepage nav and footer exactly.
```

### 4. `/changelog`

```
Build the "/changelog" page for ScaredX, following SHARED CONTEXT above.

Sections:
1. Hero: eyebrow "CHANGELOG," headline "What's new in ScaredX."
2. A vertical log list: each entry has a monospace version/date on the left 
   (e.g. "v2.14 — 2026.06.12"), a bold title, and 2-3 ">" bulleted change 
   lines below. Tag entries with plain monospace bracket labels like "[NEW]," 
   "[FIX]," "[IMPROVED]" — no color-coding, just text.
3. Entries reveal on scroll via ScrollTrigger, sliding up with a slight stagger 
   as each comes into view, separated by hairline dividers — no card 
   backgrounds.
4. Optional: a sticky "jump to version" mini-nav on the side, monospace, that 
   smooth-scrolls (GSAP scrollTo) to the matching entry.

Reuse homepage nav and footer exactly.
```

---

## SECURITY

### 5. `/trust-center`

```
Build the "/trust-center" page for ScaredX, following SHARED CONTEXT above.

Sections:
1. Hero: eyebrow "TRUST CENTER," headline "Built to be trusted by the teams 
   it protects."
2. A row of certification tags in hairline-bordered boxes (plain monospace 
   text, no badge icons): "SOC 2 TYPE II," "ISO 27001," "GDPR," "CCPA." Each 
   tag does a subtle scale-up on hover (anime.js, fast, no bounce).
3. A live-feeling status block: monospace uptime stat (e.g. "99.98% uptime — 
   last 90 days") next to a small white dot with a soft pulsing glow animation 
   (CSS keyframes, 2s ease-in-out infinite) — same dot style as the homepage 
   footer status line.
4. A document request list: rows with hairline dividers ("SOC 2 Report," 
   "Penetration Test Summary," "Data Processing Agreement"), each with a 
   "Request access" ghost button that opens a simple modal form (Name, Work 
   email, Company) on click — GSAP fade/scale-in for the modal.
5. Closing CTA: "Talk to security" button.

Reuse homepage nav and footer exactly.
```

### 6. `/compliance`

```
Build the "/compliance" page for ScaredX, following SHARED CONTEXT above.

Sections:
1. Hero: eyebrow "COMPLIANCE," headline "Map every finding to the standard 
   that matters."
2. A list of frameworks as rows with hairline dividers: framework name 
   (display font) left, one-line coverage description middle, monospace 
   status tag right ("[SUPPORTED]") — all in plain white text, no green/red 
   coding. Rows fade/slide in staggered on scroll.
3. A terminal panel showing a sample auto-generated compliance report excerpt, 
   typed in via the same line-by-line GSAP typing effect used elsewhere.
4. Closing CTA: "See a sample report" ghost button.

Reuse homepage nav and footer exactly.
```

### 7. `/bug-bounty`

```
Build the "/bug-bounty" page for ScaredX, following SHARED CONTEXT above. 
This is ScaredX's own vulnerability disclosure program (bugs in ScaredX 
itself).

Sections:
1. Hero: eyebrow "BUG BOUNTY," headline "Found a flaw in ScaredX? We want to 
   know."
2. Two-column scope section split by a vertical hairline: "In scope" / "Out 
   of scope," each a ">" bulleted list.
3. A rewards table: rows with hairline dividers, severity level left (plain 
   uppercase text: Critical / High / Medium / Low), reward range in monospace 
   right. No colored severity badges.
4. A short "how to report" explainer ending in a single "Submit a report" 
   button that opens a report form (could be a real form or a mailto: link — 
   ask the user which, default to a simple modal form with GSAP fade-in if 
   unspecified).

Reuse homepage nav and footer exactly.
```

### 8. `/responsible-disclosure`

```
Build the "/responsible-disclosure" page for ScaredX, following SHARED 
CONTEXT above. This establishes the reusable LEGAL PAGE TEMPLATE used by all 
four legal pages later — build it as a reusable layout component if the 
framework supports it.

Template:
1. Hero: eyebrow matching the page title, large headline, monospace "Last 
   updated: [date]" line below.
2. A sticky left-side table of contents (monospace, becomes active/bolded for 
   the section currently in view — implement with ScrollTrigger or 
   IntersectionObserver to highlight the active link as the user scrolls).
3. A narrow-width, single-column long-form text body on the right with 
   section headers (display font, modest size) and hairline dividers between 
   sections — no large empty gaps.

Content sections for this specific page: "Reporting a vulnerability," "Our 
commitment," "Timeline," "Safe harbor." Write real, finished copy for each 
(2-4 sentences per section) — no lorem ipsum.

Reuse homepage nav and footer exactly. Keep this page calmer than the rest — 
minimal motion, just a simple fade-in on load and smooth-scroll when a TOC 
link is clicked.
```

---

## COMPANY

### 9. `/about`

```
Build the "/about" page for ScaredX, following SHARED CONTEXT above.

Sections:
1. Hero: eyebrow "ABOUT," headline "We think like attackers so you don't have 
   to find out the hard way," same line-reveal animation as homepage hero.
2. A narrative section: 2-3 short paragraphs in a narrow centered column 
   about why ScaredX exists, fading in on scroll.
3. A metrics strip reusing the homepage's monospace count-up number animation 
   (anime.js, triggered on scroll into view): founding year, team size, 
   total vulnerabilities found to date.
4. A team list: plain rows (name in display font, role in monospace gray) 
   separated by hairline dividers — text-led, no headshot photo grid. Each 
   row slides in staggered on scroll.
5. Closing CTA: "View open roles" ghost button linking to /careers.

Reuse homepage nav and footer exactly.
```

### 10. `/careers`

```
Build the "/careers" page for ScaredX, following SHARED CONTEXT above.

Sections:
1. Hero: eyebrow "CAREERS," headline "Work on the problems attackers already 
   solved."
2. A values section: 3-4 rows separated by hairline dividers, each with a 
   bold short title + one sentence, staggered reveal on scroll.
3. A live filter/search input (same pattern as /integrations) above an open 
   positions list. List rows: role title (display font) left, monospace 
   department/location tags middle, "Apply" ghost button right — separated 
   by hairline dividers. Implement real client-side filtering by role/team if 
   feasible; otherwise visual-only with a note.
4. Closing line inviting general applications with a monospace email link.

Reuse homepage nav and footer exactly.
```

### 11. `/blog`

```
Build the "/blog" index page for ScaredX, following SHARED CONTEXT above.

Sections:
1. Hero: eyebrow "BLOG," headline "Notes from the field."
2. A category filter row: plain text tabs (active tab underlined white, 
   inactive muted gray), no pill buttons — switching tabs filters the list 
   below (client-side).
3. A featured post block at top: larger than the rest, title + one-line 
   excerpt + monospace date/read-time, text-led with no thumbnail image.
4. Below, a list of further posts as rows separated by hairline dividers: 
   title (display font), short excerpt (muted gray), monospace date/category 
   tag right. Rows stagger-reveal on scroll.

Reuse homepage nav and footer exactly. (If individual blog post pages are 
needed too, ask before building — this prompt covers only the index.)
```

### 12. `/contact`

```
Build the "/contact" page for ScaredX, following SHARED CONTEXT above.

Sections:
1. Hero: eyebrow "CONTACT," headline "Talk to the team."
2. Two columns split by a vertical hairline:
   - Left: a real working contact form (Name, Work email, Company, Message) 
     with hairline-bordered inputs, sharp corners, solid white "Send message" 
     submit button. On submit, show a success state inline (text changes to 
     a monospace confirmation line, GSAP fade) rather than just an alert.
   - Right: plain text contact routes — "Sales," "Support," "Security" each 
     with a monospace email address, plus a short response-time line.
3. No map graphic or illustration.

Reuse homepage nav and footer exactly.
```

---

## LEGAL

All four pages below reuse the LEGAL PAGE TEMPLATE built in `/responsible-disclosure` 
(hero + "Last updated" line, sticky scroll-spy table of contents, narrow 
long-form body, hairline section dividers). Build each by extending that same 
component with new content — do not rebuild the layout from scratch each time.

### 13. `/terms-of-service`

```
Build the "/terms-of-service" page for ScaredX using the existing LEGAL PAGE 
TEMPLATE from /responsible-disclosure, following SHARED CONTEXT above.

Content sections: "Acceptance of terms," "Use of the platform," "Account 
responsibilities," "Limitation of liability," "Termination," "Governing law." 
Write real, finished legal-style copy for each section (this is placeholder/ 
template legal text for a design mockup, not a substitute for actual legal 
review — write it as plausible, properly worded ToS language).

Reuse homepage nav and footer exactly.
```

### 14. `/privacy-policy`

```
Build the "/privacy-policy" page for ScaredX using the existing LEGAL PAGE 
TEMPLATE, following SHARED CONTEXT above.

Content sections: "Information we collect," "How we use your data," "Data 
retention," "Your rights," "International data transfers," "Contact us about 
privacy." Write real, finished placeholder copy for each section in proper 
privacy-policy language.

Reuse homepage nav and footer exactly.
```

### 15. `/dpa`

```
Build the "/dpa" (Data Processing Agreement) page for ScaredX using the 
existing LEGAL PAGE TEMPLATE, following SHARED CONTEXT above.

Content sections: "Definitions," "Scope of processing," "Sub-processors," 
"Security measures," "International transfers," "Audit rights." Add a small 
hairline-bordered "Download PDF" button near the hero (monospace label) since 
DPAs are commonly requested as signed documents — wire it to trigger a 
download if a PDF generation approach is available, otherwise a placeholder 
action with a note for the user to connect later.

Reuse homepage nav and footer exactly.
```

### 16. `/cookie-policy`

```
Build the "/cookie-policy" page for ScaredX using the existing LEGAL PAGE 
TEMPLATE, following SHARED CONTEXT above.

Content sections: "What cookies are," "Cookies we use," "Essential vs 
optional cookies," "Managing your preferences." Below the text body, add a 
real working cookie-preferences control: 2-3 toggle rows ("Essential" — 
locked on/disabled, "Analytics," "Marketing") using the same minimal white 
toggle switch component built for the pricing page's Monthly/Lifetime switch. 
Toggling should update local component state (no need to wire real cookie 
logic unless asked).

Reuse homepage nav and footer exactly.
```

---

## Build order

Same logic as before — build pages in an order where reusable patterns get 
established once, then reused:

1. `/pricing` (extends existing toggle + adds comparison table)
2. `/platform`
3. `/integrations` (establishes filter/search + filtering logic)
4. `/changelog`
5. `/trust-center`
6. `/compliance`
7. `/bug-bounty`
8. `/responsible-disclosure` (establishes the LEGAL PAGE TEMPLATE component)
9. `/terms-of-service`
10. `/privacy-policy`
11. `/dpa`
12. `/cookie-policy`
13. `/about`
14. `/careers` (reuses filter pattern from /integrations)
15. `/blog`
16. `/contact`

After each page, check it still imports/reuses the same nav, footer, button, 
and toggle components rather than re-declaring new versions of them — that's 
what keeps 16 pages feeling like one site instead of 16 different ones.