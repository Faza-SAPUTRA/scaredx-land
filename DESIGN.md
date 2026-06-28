# DESIGN.md — ScaredX

This file defines the persistent design system for the ScaredX landing page. 
Upload or paste this into Stitch as project context before running section 
prompts, so every generation stays consistent instead of drifting style each 
time.

---

## Product

**ScaredX** — an offensive security / penetration testing platform used by 
red teams and security engineers to simulate real-world cyberattacks, find 
vulnerabilities before attackers do, and generate audit-ready reports.

## Mood / Art Direction

Black-ops control room / surveillance terminal. This is software used by 
people who get called in after a company gets breached — not a friendly, 
playful startup tool. Confident, technical, restrained. No clutter, no 
mascots, no illustrations of people.

---

## Color Palette — strict monochrome, no exceptions

| Token | Hex | Usage |
|---|---|---|
| `bg-primary` | `#050505` | Page background, near-true black |
| `bg-surface` | `#0D0D0D` | Elevated panels, terminal windows |
| `bg-surface-alt` | `#141414` | Secondary elevated surface, hover state |
| `text-primary` | `#FAFAFA` | Headlines, primary body text |
| `text-secondary` | `#8A8A8A` | Supporting text, captions |
| `border-hairline` | `#232323` | Dividers, separators — used instead of card shadows |
| `glow-white` | `#FFFFFF` | Emphasis, glow/blur effects, active states |

**Rule:** No color other than black, white, and grays appears anywhere on the 
page. All emphasis comes from brightness, contrast, and glow — never from hue. 
No colored "popular" badges, no colored icons, no colored links.

---

## Typography

| Role | Font direction | Usage |
|---|---|---|
| Display / Headline | Tight, condensed technical grotesk (e.g. Space Grotesk) | Large headlines, uppercase eyebrow labels, tight letter-spacing |
| Body | Clean humanist sans (e.g. Inter) | Paragraphs, descriptions — comfortable line-height |
| Monospace | Technical mono (e.g. JetBrains Mono) | Terminal output, scan logs, code, pricing numbers, FAQ indices, status lines |

**Rule:** The contrast between the display font (human-facing copy) and the 
monospace font (system output) is a core visual signal. Anything that looks 
like it came "from the machine" — logs, prices, code, status — is monospace. 
Anything written "by us" to the reader is display/body.

---

## Layout Rules

- Editorial, asymmetric layouts. Avoid generic equal-width 3-column or 
  6-icon grids.
- Hairline dividers (`border-hairline`) instead of card borders + shadows 
  wherever possible — sections should feel like a spec sheet, not floating 
  boxes.
- Generous whitespace.
- Sharp corners. Border radius 2px maximum — nothing rounded or soft.
- Buttons: primary = solid white fill, black text. Secondary = ghost button, 
  1px white border, transparent fill.

---

## Signature Element

A wireframe sphere / network-node graphic made of thin white lines on black, 
appearing behind the hero headline and reappearing (smaller) before the final 
CTA. This is the one visual motif that should make the page recognizable — 
keep it consistent in style everywhere it appears.

---

## Copy Voice

- Plain, confident, technical English. No exclamation points.
- No "supercharge," "unlock," "seamless," "game-changer," "revolutionize."
- Write like one security engineer explaining the product to another.
- Claims should sound specific and falsifiable (numbers, timeframes, named 
  standards) rather than vague superlatives.
- Buttons are actions, not nouns: "Run a free scan," not "Get Started."

---

## Page Structure (section order)

1. Hero
2. How it works (narrative attack-chain sequence)
3. Capabilities (asymmetric, terminal panel + stacked text rows)
4. Proof / metrics
5. Pricing (3 tiers, Monthly / Lifetime toggle)
6. Integrations
7. FAQ
8. Final CTA
9. Footer

---

## What to avoid

- Colored accents of any kind
- Rounded, soft, "friendly SaaS" card styling
- Generic numbered 01/02/03 icon grids
- Client logo walls
- Multiple testimonial cards with headshots
- Stock illustration of people, lock icons as clipart, generic shield graphics