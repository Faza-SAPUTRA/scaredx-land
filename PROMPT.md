Build a premium, commercial-grade landing page for "ScaredX" — an offensive 
security / penetration testing platform used by red teams and security engineers 
to simulate real-world attacks, find vulnerabilities before attackers do, and 
generate audit-ready reports.

This must NOT look like a generic SaaS template. Avoid the default pattern of: 
hero -> logo strip -> 6-icon feature grid -> code screenshot -> 3-tier pricing -> 
3 testimonial cards -> FAQ accordion -> CTA -> footer, all in flat static blocks. 
That structure is banned. Every section below has been deliberately designed to 
break that pattern — build it exactly as described, do not simplify it back into 
generic cards.

═══════════════════════════════════════
ART DIRECTION
═══════════════════════════════════════

Mood: black-ops / surveillance terminal / high-end security firm. Think the 
control room of a company that gets hired when banks get breached — not a 
playful startup.

Color palette — STRICT monochrome, no exceptions, no accent color:
- Background: #050505 (near-true black, not pure #000 — keep a hint of warmth-free depth)
- Secondary surface: #0D0D0D / #141414 for elevated panels
- Primary text: #FAFAFA
- Secondary text: #8A8A8A
- Hairline borders / dividers: #232323
- "Glow" / highlight effects: pure white (#FFFFFF) used ONLY as light, opacity, 
  and blur — never as a colored accent. All emphasis comes from light intensity, 
  contrast, and motion, not color.
- Optional: a subtle white noise/grain texture overlay (3-4% opacity) across the 
  whole page for a tactical, screen-glow feel.

Typography:
- Display face: a tight, technical grotesk with slightly condensed width — e.g. 
  "Neue Montreal", "General Sans", or "Söhne" (use a close Google Fonts 
  alternative like "Space Grotesk" or self-hosted equivalents). Used at large 
  sizes, tight letter-spacing, uppercase for labels.
- Body face: a clean humanist sans for readability — e.g. "Inter" or "Geist" — 
  at comfortable line-height (1.6+).
- Monospace face: "JetBrains Mono" or "Geist Mono" for ALL technical content — 
  terminal output, scan logs, code snippets, CVE IDs, pricing numbers. The 
  contrast between display sans (human-facing copy) and monospace (system 
  output) is a core part of the visual language — use it consistently to 
  separate "what we say" from "what the machine says."

Signature element (the one thing this page is remembered for):
A persistent, full-viewport WebGL/Canvas "threat radar" — a slowly rotating 3D 
wireframe sphere/globe made of thin white lines, with small pulse-points 
representing live "attack attempts" pinging across it, sitting behind the hero 
content with heavy parallax depth. This is not decoration — it's the thesis: 
ScaredX sees attacks happen in real time. It should follow cursor movement with 
subtle 3D rotation (mousemove -> rotateX/rotateY via GSAP) and continue idly 
rotating on its own. Render with Three.js if available, otherwise a CSS 3D 
transform fallback grid.

═══════════════════════════════════════
TECH STACK FOR MOTION
═══════════════════════════════════════

- GSAP + ScrollTrigger for all scroll-driven choreography, pinning, and section 
  transitions.
- anime.js for micro-interactions: button hovers, number counters, text 
  scramble/decode effects, stagger reveals on small UI elements.
- Three.js (or pure CSS 3D transforms with perspective if Three.js isn't 
  available in the environment) for the hero's 3D radar/globe and for a 
  scroll-pinned 3D "attack vector" visualization in the product section.
- Respect prefers-reduced-motion: provide a reduced-motion fallback that keeps 
  fades/opacity but removes 3D rotation and parallax.
- All motion should feel mechanical and precise — easing curves like 
  power3.inOut or expo.out, NOT bouncy/playful easing. No elastic, no bounce, 
  ever. This is a security product; motion should feel like a system executing 
  a command, not a toy.

═══════════════════════════════════════
SECTION-BY-SECTION SPEC
═══════════════════════════════════════

1. PRE-LOADER (load sequence)
   On first load, before anything else renders: a centered monospace line that 
   types out "INITIALIZING SCAREDX_CORE..." character by character (anime.js 
   text reveal), followed by a fast fake-terminal boot log (3-4 lines, 
   monospace, small, fading in/out quickly), then the lines collapse upward and 
   the real page fades in with the 3D radar already mid-rotation. Total duration 
   under 2.5s, skippable on click/scroll.

2. HERO
   Not the "headline + subhead + two buttons + screenshot" template. Instead:
   - Top-left: small eyebrow label in monospace, uppercase, letter-spaced: 
     "OFFENSIVE SECURITY, AUTOMATED"
   - Massive headline (display face, ~7-9vw, tight leading) split across lines 
     that GSAP reveals line-by-line with a clip-path wipe (not fade) on load, 
     staggered ~0.08s apart: something like "FIND THE BREACH / BEFORE THEY DO"
   - The 3D radar sphere sits behind/around the headline, large enough to bleed 
     off the viewport edges, with the headline in front (z-index layering, 
     mix-blend-mode: difference on the radar lines where they cross the text 
     for a high-tech intersection effect).
   - Below headline: one tight sentence of body copy, secondary text color, 
     max-width ~480px.
   - CTA row: one primary button "Run a free scan" (solid white bg, black text, 
     sharp corners or 2px radius max) and one secondary "Watch it work" (ghost 
     button, white 1px border) — on hover, primary button text does a quick 
     anime.js character-scramble effect before settling (like a terminal 
     re-rendering text).
   - Bottom of hero: a horizontal, auto-scrolling (marquee, CSS or GSAP) 
     monospace ticker of live fake scan results: "PORT 443 — SCANNED ✓  ·  
     CVE-2024-XXXX — DETECTED  ·  TLS CONFIG — VERIFIED  ·  ..." This replaces 
     the generic "trusted by" logo strip entirely. No client logos — security 
     buyers don't trust logos, they trust evidence.

3. THE PIVOT (scroll-pinned 3D sequence) — this replaces the generic feature 
   grid
   A full-height pinned section (GSAP ScrollTrigger pin: true) where scrolling 
   drives a 3D attack-chain animation instead of revealing static cards:
   - Step 1 (scroll 0-25%): A single white wireframe node appears center-stage 
     in 3D space, labeled "ENTRY POINT — Exposed API"
   - Step 2 (25-50%): Camera/scene rotates (via GSAP tweening Three.js camera 
     or CSS 3D group rotation), a second node connects with a thin animated 
     line, labeled "LATERAL MOVEMENT — Credential Reuse"
   - Step 3 (50-75%): Third node connects, scene zooms slightly, labeled 
     "PRIVILEGE ESCALATION — Misconfigured IAM"
   - Step 4 (75-100%): All nodes flash white simultaneously, then the whole 
     graph "resolves" into a single checkmark/lock icon, and text overlays: 
     "SCAREDX FOUND THIS PATH IN 4 MINUTES."
   Each step's label types in via monospace, character by character, pinned to 
   the same screen position while the 3D graph behind it transforms. This 
   single scroll-driven sequence carries the entire "how it works" narrative — 
   no separate numbered 01/02/03 cards needed, because the scroll position 
   itself IS the sequence.

4. CAPABILITIES (NOT a 6-icon grid)
   An asymmetric, editorial layout — one large featured capability (taking 
   ~60% width) with a live-feeling animated mock terminal showing real scan 
   output streaming line-by-line (monospace, GSAP-timed typing, occasional 
   line highlights in white), paired with 3-4 smaller capability entries 
   stacked beside it as plain text rows (label + one sentence, separated by 
   hairline dividers, NOT boxed cards) that fade/slide in on scroll with 
   ScrollTrigger, staggered. Capabilities to cover: continuous attack 
   simulation, zero-day-aware scanning, compliance-ready reporting 
   (SOC2/ISO27001/PCI), API + CI/CD integration, infrastructure-as-code scanning. 
   Write real, specific copy — not "Powerful. Secure. Reliable."

5. PROOF / METRICS (replaces testimonial cards)
   Full-width dark band. 3-4 large monospace numbers (anime.js count-up 
   animation triggered on scroll into view) with terse labels underneath, e.g.:
   "14,200+ vulnerabilities found this month" / "< 6 min average time-to-detect" 
   / "0 false-positive tolerance policy breaches." Numbers should feel pulled 
   from a live dashboard, not marketing fluff. Below the numbers, ONE real 
   testimonial only (not three generic ones), styled as a quoted excerpt from a 
   security report/audit document rather than a smiling-headshot card — 
   monospace attribution line like a citation: "— Security Lead, FinTech Co."

6. PRICING — three tiers, two billing modes
   Build a working toggle switch (not just visual — actually re-renders prices) 
   between "Monthly" and "Lifetime" billing. When Lifetime is selected, every 
   plan should visually mark itself with a small monospace tag like 
   "[ ONE-TIME ]" and the recurring price area morphs (GSAP) into a single 
   one-time figure — animate the price change with a digit-roll/odometer effect 
   (anime.js) rather than an instant swap.
   
   Three tiers:
   - STARTER — for individual security engineers / small teams running 
     occasional scans. Monthly price + lifetime price. Core scanning, limited 
     targets, community support.
   - OPERATOR (marked "Most deployed") — for active red teams. Monthly + 
     lifetime price. Unlimited targets, full attack-chain simulation, 
     compliance reports, priority support, API access.
   - ENTERPRISE — custom/contact pricing always (no lifetime toggle effect 
     needed here, stays "Contact us"). Dedicated infrastructure, SSO/SAML, 
     custom SLAs, on-prem deployment option.
   
   Cards should be unbordered-by-default with only a hairline separator 
   between them (like a spec sheet, not three floating boxes with shadows) — 
   the middle "Operator" tier gets elevated visually via a subtle white 
   top-glow (box-shadow/blur, no color) and a slightly raised position 
   (translateY), not a colored "popular" badge.
   List each tier's included features as a real spec list, monospace bullets 
   (›) not generic checkmarks.

7. INTEGRATION STRIP
   Replace any generic "works with everything" logo wall with a horizontal 
   row of monospace command-line snippets showing ScaredX being invoked from 
   real contexts: `$ scaredx scan --target=prod-api`, inside a GitHub Actions 
   yaml snippet, inside a Slack alert mockup. Each one fades in on scroll, 
   slight 3D tilt on hover (CSS perspective + GSAP).

8. FAQ
   Keep it functional but give it presence: each question sits in a row with 
   a monospace index like a file path (e.g. "/faq/01") instead of a plain 
   accordion chevron-only look. Expand/collapse animated with GSAP height 
   tween + the answer text revealed via a quick clip-path wipe, not opacity 
   fade. Cover at minimum: lifetime plan terms, compliance scope, 
   self-hosted/on-prem option, supported environments, free trial scope.

9. FINAL CTA
   Full-bleed near-black section. The 3D radar sphere from the hero reappears, 
   smaller, off to one side, rotating faster as if "armed." Headline: short, 
   direct, imperative ("See what an attacker would find first" or similar — 
   write 2-3 options and pick the sharpest). One CTA button only. No clutter.

10. FOOTER
    Minimal, hairline-divided columns, monospace category labels 
    (PRODUCT / SECURITY / COMPANY / LEGAL), generous whitespace, small 
    grayscale wordmark. Include a tiny live-feeling status line: 
    "● ALL SYSTEMS OPERATIONAL" in monospace with a softly pulsing white dot 
    (CSS animation, 2s ease-in-out infinite).

═══════════════════════════════════════
COPYWRITING RULES
═══════════════════════════════════════

- Write in plain, confident, technical English. No exclamation points. No 
  "supercharge," "unlock," "seamless," "game-changer," "revolutionize."
- Address the reader as a practitioner, not a buyer persona — write like one 
  security engineer explaining the product to another.
- Every claim should sound falsifiable/specific (numbers, timeframes, named 
  standards) rather than vague superlatives.
- Button labels are actions, not nouns: "Run a free scan," not "Get Started." 
  "Talk to sales," not "Contact."

═══════════════════════════════════════
TECHNICAL / QUALITY BAR
═══════════════════════════════════════

- Fully responsive down to mobile: on small screens, simplify the pinned 3D 
  sequence into a vertically stacked, simpler scroll-reveal (keep the 
  narrative, drop the heavy 3D pin) rather than breaking it.
- Visible keyboard focus states on all interactive elements (white outline, 
  2px, offset).
- prefers-reduced-motion fallback as described above.
- No placeholder lorem ipsum anywhere — every section should ship with real, 
  finished copy as specified above.
- Performance: lazy-init the Three.js scene, throttle scroll listeners, and 
  keep the grain/noise overlay as a single lightweight CSS layer, not a 
  rendered texture per frame.

Build this as a single cohesive page, not a kit of disconnected sections. The 
3D radar motif, the monospace/display type contrast, and the strict black/white 
palette should feel like one consistent system from the preloader to the footer.