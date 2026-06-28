const eyebrow = (text) => `<p class="eyebrow">${text}</p>`;

const hero = ({ label, lines, description, meta = "", action = "" }) => `
  <section class="page-hero">
    <div class="page-orbit" aria-hidden="true"><i></i><i></i><i></i><span></span></div>
    <div class="wrap page-hero-inner">
      ${eyebrow(label)}
      <h1>${lines.map((line) => `<span class="headline-line"><span>${line}</span></span>`).join("")}</h1>
      ${description ? `<p class="page-lede">${description}</p>` : ""}
      ${meta ? `<p class="page-meta mono">${meta}</p>` : ""}
      ${action}
    </div>
  </section>`;

const sectionHead = (index, label, title, copy = "") => `
  <div class="section-heading page-section-heading">
    <div><p class="section-index mono">/${index}</p>${eyebrow(label)}</div>
    <h2>${title}</h2>
    ${copy ? `<p>${copy}</p>` : "<span></span>"}
  </div>`;

const terminal = (title, lines) => `
  <div class="terminal-panel page-terminal" data-page-terminal>
    <div class="terminal-bar"><span>● ● ●</span><b>${title}</b><em>LIVE</em></div>
    <div class="terminal-lines">
      ${lines.map((line, index) => `<p><i>${String(index + 1).padStart(2, "0")}</i>${line}</p>`).join("")}
      <p class="cursor"><i>${String(lines.length + 1).padStart(2, "0")}</i>_</p>
    </div>
    <div class="terminal-meta mono"><span>SESSION VERIFIED</span><span>OUTPUT SIGNED</span><span>DEPTH 03</span></div>
  </div>`;

const closingCta = (copy, label, href = "/contact") => `
  <section class="page-cta">
    <div class="wrap page-cta-inner">
      <p>${copy}</p>
      <a class="button button-primary scramble" data-label="${label.toUpperCase()}" href="${href}">${label}</a>
    </div>
  </section>`;

const faq = (items, start = 1) => `<div class="faq-list page-faq">
  ${items.map((item, index) => `<article class="faq-item"><button type="button" aria-expanded="false"><span class="mono">/faq/${String(index + start).padStart(2, "0")}</span><strong>${item[0]}</strong><i>+</i></button><div class="faq-answer"><p>${item[1]}</p></div></article>`).join("")}
</div>`;

const rowList = (items, className = "page-row-list") => `<div class="${className}">
  ${items.map((item, index) => `<article class="page-row" data-reveal-row>
    <span class="row-index mono">${String(index + 1).padStart(2, "0")}</span>
    <div><h3>${item[0]}</h3><p>${item[1]}</p></div>
    ${item[2] ? `<span class="row-status mono">${item[2]}</span>` : ""}
  </article>`).join("")}
</div>`;

const plans = () => `<div class="plans">
  <article class="plan">
    <div><p class="plan-kicker">STARTER</p><p>For individual security engineers</p></div>
    <div class="price" data-monthly="49" data-lifetime="499"><span>$</span><strong>49</strong><small>/MO<br />BILLED MONTHLY</small></div>
    <span class="one-time mono">[ ONE-TIME ]</span>
    <ul><li>5 scan targets</li><li>Core scanning engine</li><li>Community support</li><li>30-day evidence retention</li></ul>
    <a class="button button-ghost" href="/contact">RUN STARTER</a>
  </article>
  <article class="plan featured">
    <div class="most-deployed mono">MOST DEPLOYED</div>
    <div><p class="plan-kicker">OPERATOR</p><p>Professional offensive operations</p></div>
    <div class="price" data-monthly="199" data-lifetime="1990"><span>$</span><strong>199</strong><small>/MO<br />BILLED MONTHLY</small></div>
    <span class="one-time mono">[ ONE-TIME ]</span>
    <ul><li>Unlimited targets</li><li>Full attack-chain simulation</li><li>Compliance reports</li><li>Priority support</li><li>API access</li></ul>
    <a class="button button-primary" href="/contact">DEPLOY NOW</a>
  </article>
  <article class="plan">
    <div><p class="plan-kicker">ENTERPRISE</p><p>Custom infrastructure and compliance</p></div>
    <div class="price contact"><strong>CONTACT_US</strong><small>QUOTE BASIS</small></div>
    <ul><li>Dedicated infrastructure</li><li>SSO/SAML</li><li>Custom SLAs</li><li>On-premise deployment</li></ul>
    <a class="button button-ghost" href="/contact">TALK TO SALES</a>
  </article>
</div>`;

const billingToggle = () => `<div class="billing-toggle" role="group" aria-label="Billing period">
  <button class="active" type="button" data-mode="monthly" aria-pressed="true">MONTHLY</button>
  <button class="toggle-track" type="button" aria-label="Toggle lifetime billing"><i></i></button>
  <button type="button" data-mode="lifetime" aria-pressed="false">LIFETIME</button>
</div>`;

const modal = (id, title, fields, submitLabel = "SUBMIT REQUEST") => `
  <div class="modal-backdrop" id="${id}" aria-hidden="true">
    <div class="request-modal" role="dialog" aria-modal="true" aria-labelledby="${id}-title">
      <button class="modal-close" type="button" data-modal-close aria-label="Close modal">×</button>
      ${eyebrow("SECURE REQUEST")}
      <h2 id="${id}-title">${title}</h2>
      <form data-modal-form>
        ${fields.map((field) => `<label><span class="mono">${field[0]}</span>${field[2] === "textarea" ? `<textarea name="${field[1]}" required></textarea>` : `<input name="${field[1]}" type="${field[2] || "text"}" required />`}</label>`).join("")}
        <button class="button button-primary" type="submit">${submitLabel}</button>
        <p class="form-status mono" aria-live="polite"></p>
      </form>
    </div>
  </div>`;

const legalSections = {
  responsible: [
    ["Reporting a vulnerability", "Send the affected controller route, firmware target, or authentication flow with clear reproduction steps to security@scaredx.security. Remove credentials, local settings, logs, and device identifiers before attaching evidence. We acknowledge valid submissions within two business days."],
    ["Our commitment", "We investigate controller, loopback API, authentication, and firmware-integrity reports in good faith. Researchers receive status updates while we reproduce the issue, identify the affected release, and prepare a fix or operational mitigation."],
    ["Timeline", "Issues that expose local controller access or firmware integrity receive initial triage within 24 hours. We target a fix or documented mitigation within 30 days, with release timing communicated when hardware validation requires additional testing."],
    ["Safe harbor", "Good-faith research that avoids accessing another user's PC, credentials, profiles, or connected hardware is considered authorized under this policy. Do not disrupt the local controller or test third-party services without their written permission."]
  ],
  terms: [
    ["Acceptance of terms", "By accessing the ScaredX platform, you agree to these terms and any order form executed by your organization. If you use the platform on behalf of an entity, you represent that you have authority to bind that entity."],
    ["Use of the platform", "You may use ScaredX only on a PC and supported hardware you own or are authorized to control. You are responsible for following the rules of any game, application, service, or environment in which you enable computer-vision assistance or hardware output."],
    ["Account responsibilities", "You are responsible for protecting authorization credentials, reviewing controller settings, and confirming the selected firmware target before flashing hardware. Activity performed through your local controller is treated as authorized unless you report account compromise."],
    ["Limitation of liability", "To the maximum extent permitted by law, indirect, incidental, and consequential damages are excluded. Aggregate liability is limited to fees paid for the service during the twelve months preceding the event giving rise to the claim."],
    ["Termination", "Either party may terminate for material breach that remains uncured for thirty days after notice. On termination, authorization access ends; local settings, profiles, and logs remain on the user's PC until the user removes them."],
    ["Governing law", "These terms are governed by the law identified in the applicable order form, without regard to conflict-of-law principles. Disputes will be resolved in the courts specified there."]
  ],
  privacy: [
    ["Information we collect", "ScaredX stores controller settings, named profiles, runtime logs, firmware metadata, and active profile state on the local PC. Authentication requests may include account or device information required by the configured authorization service."],
    ["How we use your data", "Local data is used to run capture, detection, controller settings, diagnostics, and hardware output. Authentication information is used to verify access. We do not use local capture frames, profiles, or HID commands for advertising."],
    ["Data retention", "The local controller keeps settings, profiles, and logs in its runtime data directory until the user changes or deletes them. Authentication records follow the retention terms of the configured authorization provider."],
    ["Your rights", "Depending on location, you may request access, correction, deletion, restriction, or portability of personal information. We verify requests before responding and complete valid requests within the period required by law."],
    ["International data transfers", "Most controller processing remains on the local PC. Where authentication or support data crosses borders, the responsible service provider's transfer terms and safeguards apply."],
    ["Contact us about privacy", "Privacy questions and rights requests can be sent to privacy@scaredx.security. We will confirm receipt and identify any additional information required to verify the request."]
  ],
  dpa: [
    ["Definitions", "Customer is the controller for personal data entered into ScaredX, and ScaredX acts as processor only where account authorization or support services receive that data. Local controller data remains under the customer's direct control."],
    ["Scope of processing", "Processing is limited to account authorization, access status, and information intentionally supplied for support. Capture frames, local settings, profiles, logs, and HID commands are processed on the user's PC by default."],
    ["Sub-processors", "Any authentication, hosting, or support provider that processes personal data must be documented and bound by appropriate confidentiality and data-protection terms."],
    ["Security measures", "Measures include exact-origin CORS for hosted controller access, local loopback routing, firmware checksum verification, authenticated access, explicit configuration validation, and controlled log storage."],
    ["International transfers", "Where authorization or support data is transferred internationally, an applicable transfer mechanism and supplementary safeguards will be used as required by law."],
    ["Audit rights", "Customers may request available documentation describing authorization, local data boundaries, firmware verification, and controller access. Additional review terms can be agreed where legally required."]
  ],
  cookies: [
    ["What cookies are", "Cookies are small browser records used to maintain sessions and remember choices. Similar local-storage technologies are covered by this policy when they serve the same function."],
    ["Cookies we use", "ScaredX uses essential authorization and preference records for the controller UI, including locally stored interface choices. Optional analytics and marketing preferences remain disabled unless selected."],
    ["Essential vs optional cookies", "Essential records support authentication, load balancing, fraud prevention, and consent storage. Analytics and marketing categories remain off until you enable them where consent is required."],
    ["Managing your preferences", "You can update optional categories below at any time. Browser controls can also remove stored records, though blocking essential records may prevent secure sign-in."]
  ]
};

const legalPage = ({ label, title, key, action = "", preferences = "" }) => {
  const sections = legalSections[key];
  return `${hero({ label, lines: [title], description: "", meta: "LAST UPDATED: 2026.06.20", action })}
    <section class="legal-layout section wrap">
      <aside class="legal-toc"><span class="mono">ON THIS PAGE</span>${sections.map((section, index) => `<a class="${index === 0 ? "active" : ""}" href="#legal-${index + 1}">${String(index + 1).padStart(2, "0")} / ${section[0]}</a>`).join("")}</aside>
      <div class="legal-copy">${sections.map((section, index) => `<section id="legal-${index + 1}" data-legal-section><p class="mono">/${String(index + 1).padStart(2, "0")}</p><h2>${section[0]}</h2><p>${section[1]}</p></section>`).join("")}${preferences}</div>
    </section>`;
};

const platformPage = () => `${hero({ label: "CONTROLLER", lines: ["ONE CONTROLLER,", "THE WHOLE <em class=\"hero-highlight\">INPUT PATH</em>"], description: "Configure targeted capture, color detection, movement behavior, profiles, and supported Arduino HID output from one local dashboard." })}
  <section class="section wrap">${sectionHead("01", "CONTROL SURFACE", "FIVE SYSTEMS. ONE RUNTIME.", "Each stage stays visible: capture input, detection state, coordinate processing, profile configuration, and hardware output.")}${rowList([
    ["Targeted screen capture", "Capture only the configured width and height around the center of the primary display."],
    ["Color profile detection", "Select built-in purple, yellow, red, and antiastra ranges or define a custom HSV profile."],
    ["Movement and trigger controls", "Configure hold or toggle activation, speed, target location, thresholds, timing, and horizontal-only behavior."],
    ["Profiles and local dashboard", "Save, activate, import, export, and delete named configurations without moving settings off the PC."],
    ["Arduino HID output", "Route movement and click commands through supported RawHID firmware and verify downloaded firmware before flashing."]
  ])}</section>
  <section class="section wrap">${sectionHead("02", "LIVE RUNTIME", "WATCH THE CONTROL PATH RESOLVE.")}${terminal("CONTROLLER_RUNTIME_SESSION", ["[CAPTURE] region 320x320 centered", "[DETECT] preset PURPLE / target acquired", "[SMOOTH] mode v2 / filter applied", "[HID] Arduino Leonardo connected", "[PROFILE] Default configuration active"])}</section>
  ${closingCta("Open the local controller and calibrate one setting at a time.", "Request controller access")}`;

const integrationGroups = [
  ["Controller", [["Loopback API", "Connect the dashboard to the local controller at 127.0.0.1:8765/api."], ["Hosted Web UI", "Use the same React controller interface from an explicitly allowlisted HTTPS origin."]]],
  ["Hardware", [["Arduino Leonardo", "Flash verified RawHID firmware and route movement through the connected device."]]],
  ["Access", [["Mobile Browser", "Open controller settings from another device on the approved local access route."], ["Exact-Origin CORS", "Permit only the configured hosted frontend origin to reach the loopback controller."]]],
  ["Configuration", [["Local Profiles", "Import, export, activate, and save INI profiles from the controller interface."]]]
];

const integrationsPage = () => `${hero({ label: "CONNECTIONS", lines: ["CONNECT THE TOOLS", "ALREADY ON YOUR <em class=\"hero-highlight\">DESK</em>"], description: "Keep the runtime on the local PC while connecting the dashboard, browser access, profiles, and supported HID hardware." })}
  <section class="section wrap">${sectionHead("01", "DIRECTORY", "CONNECTED SURFACES")}
    <label class="filter-field"><span class="mono">FILTER_CONNECTIONS</span><input type="search" data-filter-input placeholder="Search by connection or category" /></label>
    <div class="filter-empty mono" data-filter-empty hidden>NO MATCHING CONNECTIONS</div>
    <div class="integration-directory">${integrationGroups.map((group) => `<section class="directory-group" data-filter-group><h2>${group[0]}</h2>${group[1].map((item) => `<article class="directory-row" data-filter-row data-search="${group[0]} ${item[0]} ${item[1]}"><strong class="mono">${item[0]}</strong><p>${item[1]}</p><button class="button button-ghost scramble" data-label="CONNECT" type="button">CONNECT</button></article>`).join("")}</section>`).join("")}</div>
  </section>`;

const pricingPage = () => `${hero({ label: "PRICING", lines: ["SIMPLE, TRANSPARENT", "<em class=\"hero-highlight\">PRICING</em>"], description: "Choose the operating model that matches your scan frequency and infrastructure boundary." })}
  <section class="section wrap pricing-page">${billingToggle()}${plans()}</section>
  <section class="section wrap">${sectionHead("01", "PLAN MATRIX", "COMPARE DEPLOYMENTS")}
    <div class="comparison-table" role="table"><div class="comparison-head" role="row"><span>CAPABILITY</span><strong>STARTER</strong><strong>OPERATOR</strong><strong>ENTERPRISE</strong></div>
      ${[
        ["Scan targets", "5", "UNLIMITED", "UNLIMITED"], ["Support SLA", "COMMUNITY", "8 HOURS", "CUSTOM"], ["Compliance reports", "—", "✓", "✓"], ["API access", "—", "✓", "✓"], ["On-prem deployment", "—", "—", "✓"]
      ].map((row) => `<div class="comparison-row" role="row">${row.map((cell, index) => `<${index ? "span" : "strong"} class="${index ? "mono" : ""}">${cell}</${index ? "span" : "strong"}>`).join("")}</div>`).join("")}
    </div>
  </section>
  <section class="section wrap"><div class="faq-heading">${eyebrow("PLAN TERMS")}<h2>PRICING_<span class="title-outline">QUERIES</span></h2></div>${faq([
    ["What happens after lifetime updates end?", "The license remains active for the version you purchased. Renew engine updates annually if you want new signatures, integrations, and major releases."],
    ["Can Operator move to on-prem later?", "Yes. Existing evidence and policy configuration can be migrated into an Enterprise deployment after infrastructure review."],
    ["Are scans metered?", "Starter limits active targets. Operator and Enterprise do not meter scan runs or evidence exports."],
    ["Is a purchase order supported?", "Annual Operator and all Enterprise contracts can be invoiced against a purchase order."]
  ])}</section>`;

const changelogEntries = [
  ["v1.0.4 — 2026.06.12", "Web controller and mobile access", "[IMPROVED]", ["Serve the React dashboard from the local controller", "Bridge hosted UI sessions through the loopback API", "Require an exact allowlisted HTTPS origin"]],
  ["v1.0.3 — 2026.05.27", "Profile workflow", "[NEW]", ["Save and activate named local profiles", "Import and export validated INI configuration", "Show the active profile in runtime status"]],
  ["v1.0.2 — 2026.05.09", "Hardware output diagnostics", "[IMPROVED]", ["Add universal RawHID mouse diagnostics", "Report controller and HID connection state", "Keep movement and click output on supported hardware"]],
  ["v1.0.1 — 2026.04.18", "Verified firmware delivery", "[NEW]", ["Download Arduino Leonardo firmware from the configured manifest", "Verify SHA-256 before flashing", "Preserve local Arduino core files during upload"]]
];

const changelogPage = () => `${hero({ label: "CHANGELOG", lines: ["WHAT'S NEW", "IN <em class=\"hero-highlight\">SCAREDX</em>"], description: "Release notes for the local controller, profiles, browser access, computer-vision runtime, and Arduino firmware workflow." })}
  <section class="section wrap changelog-layout"><aside class="version-nav mono"><span>JUMP TO</span>${changelogEntries.map((entry, index) => `<a class="${index === 0 ? "active" : ""}" href="#release-${index + 1}">${entry[0].split(" — ")[0]}</a>`).join("")}</aside><div class="changelog-list">${changelogEntries.map((entry, index) => `<article id="release-${index + 1}" data-reveal-row><div class="release-meta mono">${entry[0]} <span>${entry[2]}</span></div><h2>${entry[1]}</h2><ul>${entry[3].map((line) => `<li>${line}</li>`).join("")}</ul></article>`).join("")}</div></section>`;

const trustPage = () => `${hero({ label: "RUNTIME TRUST", lines: ["VISIBLE BY DESIGN,", "LOCAL BY <em class=\"hero-highlight\">DEFAULT</em>"], description: "ScaredX keeps capture processing, settings, profiles, logs, and hardware routing on the controller PC, with explicit boundaries for hosted access." })}
  <section class="section wrap">${sectionHead("01", "RUNTIME BOUNDARIES", "CURRENT CONTROLS")}
    <div class="cert-tags">${["LOCAL PROCESSING", "CHECKSUM VERIFIED", "EXACT ORIGIN CORS", "NO GLOBAL HOOKS"].map((tag) => `<span class="mono">${tag}</span>`).join("")}</div>
    <div class="uptime-block"><div><i></i><span class="mono">ALL SYSTEMS OPERATIONAL</span></div><strong class="mono">99.98%</strong><p>UPTIME — LAST 90 DAYS</p></div>
  </section>
  <section class="section wrap">${sectionHead("02", "CONTROLLED ACCESS", "ASSURANCE DOCUMENTS")}
    <div class="document-list">${["Runtime Safety Rules", "Firmware Manifest", "Local Data Boundary"].map((doc) => `<article><div><h3>${doc}</h3><p>Technical documentation for controller behavior, hardware delivery, and local data ownership.</p></div><button class="button button-ghost" type="button" data-modal-open="trust-modal">REQUEST ACCESS</button></article>`).join("")}</div>
  </section>${closingCta("Need a runtime boundary answered by an engineer?", "Talk to engineering", "mailto:security@scaredx.security")}${modal("trust-modal", "REQUEST TECHNICAL DOCUMENTATION", [["NAME", "name"], ["WORK EMAIL", "email", "email"], ["COMPANY", "company"]])}`;

const compliancePage = () => `${hero({ label: "OPERATIONAL CONTROLS", lines: ["EVERY INPUT PATH", "HAS A VISIBLE <em class=\"hero-highlight\">BOUNDARY</em>"], description: "The source defines explicit rules for capture scope, key-state polling, hardware output, configuration validation, and controller access." })}
  <section class="section wrap">${sectionHead("01", "IMPLEMENTATION RULES", "RUNTIME CONTROL MAPPING")}${rowList([
    ["Passive key-state polling", "Read configured key states without installing global keyboard hooks.", "[IMPLEMENTED]"],
    ["Targeted screen capture", "Capture only the configured bounding box and throttle processing to protect system resources.", "[IMPLEMENTED]"],
    ["Hardware-only output", "Send movement and click commands through supported Arduino HID instead of virtual OS input.", "[IMPLEMENTED]"],
    ["Validated local configuration", "Normalize booleans, ranges, HSV values, keybinds, and allowed origins before saving.", "[IMPLEMENTED]"]
  ])}</section>
  <section class="section wrap">${sectionHead("02", "RUNTIME OUTPUT", "BOUNDARIES REPORTED LOCALLY")}${terminal("RUNTIME_BOUNDARY_REPORT", ["capture: targeted region / active", "key input: passive polling", "mouse output: Arduino RawHID", "firmware: SHA-256 verified", "controller origin: exact match", "profiles: local storage"])}</section>
  ${closingCta("Review the runtime rules before connecting hardware.", "Review controller access", "/contact")}`;

const bugBountyPage = () => `${hero({ label: "REPORT A BUG", lines: ["FOUND A FLAW IN SCAREDX?", "WE WANT TO <em class=\"hero-highlight\">KNOW</em>"], description: "Report reproducible issues in the controller UI, loopback API, authorization flow, configuration handling, or firmware verification." })}
  <section class="section wrap">${sectionHead("01", "PROGRAM SCOPE", "TEST THE RIGHT BOUNDARY")}
    <div class="scope-columns"><article><h2>IN SCOPE</h2><ul><li>Local web controller and loopback API</li><li>Authentication and authorization state</li><li>Configuration validation and profile handling</li><li>Firmware manifest and checksum workflow</li></ul></article><article><h2>OUT OF SCOPE</h2><ul><li>Denial-of-service or load testing</li><li>Physical modification of user-owned hardware</li><li>Third-party games and services</li><li>Reports without reproducible controller impact</li></ul></article></div>
  </section>
  <section class="section wrap">${sectionHead("02", "REWARDS", "IMPACT-BASED RANGES")}
    <div class="reward-table">${[["CRITICAL", "$10,000 — $25,000"], ["HIGH", "$4,000 — $9,000"], ["MEDIUM", "$1,000 — $3,500"], ["LOW", "$250 — $750"]].map((row) => `<div><strong>${row[0]}</strong><span class="mono">${row[1]}</span></div>`).join("")}</div>
  </section>
  <section class="section wrap report-callout">${eyebrow("HOW TO REPORT")}<h2>MAKE THE CONTROLLER ISSUE REPRODUCIBLE.</h2><p>Include the affected route or component, software and firmware version, expected behavior, observed behavior, and minimal reproduction steps. Remove credentials and personal settings from logs.</p><button class="button button-primary" type="button" data-modal-open="bounty-modal">SUBMIT A REPORT</button></section>
  ${modal("bounty-modal", "SUBMIT A PRODUCT REPORT", [["NAME", "name"], ["EMAIL", "email", "email"], ["SUMMARY", "summary"], ["REPRODUCTION STEPS", "details", "textarea"]], "SEND REPORT")}`;

const aboutPage = () => `${hero({ label: "ABOUT", lines: ["VISION ON THE PC,", "MOVEMENT THROUGH <em class=\"hero-highlight\">HARDWARE</em>"], description: "ScaredX brings local computer vision, precise controller settings, and Arduino HID output into one observable runtime." })}
  <section class="section wrap narrative-copy"><p>ScaredX begins with a narrow capture region, not a full-screen black box. The controller exposes the width, height, color profile, target location, and movement settings that determine what the runtime does.</p><p>Detected coordinates pass through configurable speed and smoothing logic before any output is routed. Movement and clicks stay on supported Arduino HID hardware rather than being injected as virtual OS input.</p><p>Profiles, logs, firmware state, mobile access, and runtime diagnostics live in the same local controller so the complete input path can be inspected and adjusted.</p></section>
  <section class="proof section"><div class="wrap metrics"><div><strong class="metric mono" data-value="2021">0</strong><span>FOUNDED</span></div><div><strong class="metric mono" data-value="38">0</strong><span>SECURITY AND SYSTEMS ENGINEERS</span></div><div><strong class="metric mono" data-value="482000" data-suffix="+">0</strong><span>VULNERABILITIES VERIFIED TO DATE</span></div></div></section>
  <section class="section wrap">${sectionHead("01", "BUILDERS", "CORE TEAM")}${rowList([["Mara Voss", "Chief Executive Officer — controller product and operations"], ["Kenji Imai", "Chief Technology Officer — computer vision and local runtime"], ["Nadia Reeve", "VP Hardware — Arduino firmware and RawHID output"], ["Elias Ward", "VP Engineering — web controller and configuration systems"]], "team-list")}</section>
  ${closingCta("Build a controller whose behavior stays visible.", "View open roles", "/careers")}`;

const careersPage = () => `${hero({ label: "CAREERS", lines: ["BUILD THE FULL PATH", "FROM PIXEL TO <em class=\"hero-highlight\">HARDWARE</em>"], description: "Work across targeted capture, color detection, local controller software, configuration systems, and embedded HID output." })}
  <section class="section wrap">${sectionHead("01", "HOW WE WORK", "OPERATING PRINCIPLES")}${rowList([["Observable by default", "A user should be able to see the active profile, runtime state, capture state, and hardware state."], ["Own the boundary", "Capture, calculation, controller state, and hardware communication remain separate and testable concerns."], ["Write the failure down", "Controller errors and hardware faults become clear logs and durable engineering knowledge."], ["Calm is a technical skill", "We design predictable local systems that shut down cleanly when a dependency fails."]])}</section>
  <section class="section wrap">${sectionHead("02", "OPEN POSITIONS", "JOIN THE SYSTEM")}
    <label class="filter-field"><span class="mono">FILTER_ROLES</span><input type="search" data-filter-input placeholder="Search role, team, or location" /></label><div class="filter-empty mono" data-filter-empty hidden>NO MATCHING POSITIONS</div>
    <div class="jobs-list">${[["Computer Vision Engineer", "VISION / REMOTE"], ["Embedded Firmware Engineer", "HARDWARE / JAKARTA"], ["Frontend Controller Engineer", "PRODUCT / REMOTE"], ["Technical Support Engineer", "OPERATIONS / SINGAPORE"]].map((job) => `<article class="job-row" data-filter-row data-search="${job.join(" ")}"><h3>${job[0]}</h3><span class="mono">${job[1]}</span><a class="button button-ghost" href="mailto:careers@scaredx.security?subject=${encodeURIComponent(job[0])}">APPLY</a></article>`).join("")}</div>
    <p class="general-application">No matching role? Send a focused note to <a class="mono" href="mailto:careers@scaredx.security">careers@scaredx.security</a>.</p>
  </section>`;

const posts = [
  ["Tuning a color range without widening the capture", "How HSV bounds and a focused region change local detection behavior.", "2026.06.14", "VISION"],
  ["What moves through the RawHID boundary", "A practical look at movement commands, click state, and supported Arduino output.", "2026.05.29", "HARDWARE"],
  ["Keeping a hosted UI connected to localhost", "How the controller uses loopback routing and an exact allowlisted origin.", "2026.05.08", "CONTROLLER"],
  ["Smoothing without hiding the response", "How raw, V1, and V2 modes change movement after pauses and direction changes.", "2026.04.21", "VISION"]
];

const blogPage = () => `${hero({ label: "BLOG", lines: ["NOTES FROM", "THE <em class=\"hero-highlight\">RUNTIME</em>"], description: "Technical observations from building targeted computer vision, local controller software, and hardware-routed mouse output." })}
  <section class="section wrap blog-index"><div class="blog-filters" role="tablist">${["ALL", "VISION", "HARDWARE", "CONTROLLER"].map((filter, index) => `<button class="${index === 0 ? "active" : ""}" type="button" role="tab" aria-selected="${index === 0}" data-blog-filter="${filter}">${filter}</button>`).join("")}</div>
    <article class="featured-post" data-post data-category="CONTROLLER"><span class="mono">FEATURED / 2026.06.18 / 9 MIN</span><h2>THE CONTROL PATH SHOULD STAY VISIBLE.</h2><p>Why capture state, detection settings, coordinate processing, active profiles, and HID status belong in one local interface.</p><a href="mailto:editorial@scaredx.security">READ RUNTIME NOTE →</a></article>
    <div class="post-list">${posts.map((post) => `<article data-post data-category="${post[3]}"><div><h3>${post[0]}</h3><p>${post[1]}</p></div><span class="mono">${post[2]} / ${post[3]}</span></article>`).join("")}</div>
  </section>`;

const contactPage = () => `${hero({ label: "CONTACT", lines: ["TALK TO", "THE <em class=\"hero-highlight\">TEAM</em>"], description: "Describe your controller version, hardware target, connection state, and the behavior you need help reproducing." })}
  <section class="section wrap contact-layout"><div class="contact-form-wrap">${eyebrow("NEW REQUEST")}<h2>START WITH THE OPERATING CONTEXT.</h2><form class="contact-form" data-contact-form>
    <label><span class="mono">NAME</span><input name="name" required /></label><label><span class="mono">WORK EMAIL</span><input name="email" type="email" required /></label><label><span class="mono">COMPANY</span><input name="company" required /></label><label><span class="mono">MESSAGE</span><textarea name="message" required></textarea></label><button class="button button-primary" type="submit">SEND MESSAGE</button><p class="form-status mono" aria-live="polite"></p>
  </form></div><aside class="contact-routes">${[["ACCESS", "sales@scaredx.security", "Controller access questions answered within one business day"], ["SUPPORT", "support@scaredx.security", "Include software version, active profile, and HID state"], ["PRODUCT REPORTS", "security@scaredx.security", "Use for controller, authentication, or firmware-integrity issues"]].map((route) => `<article><span class="mono">${route[0]}</span><a class="mono" href="mailto:${route[1]}">${route[1]}</a><p>${route[2]}</p></article>`).join("")}</aside></section>`;

const cookiePreferences = `<div class="cookie-preferences"><h2>COOKIE PREFERENCES</h2>${[["Essential", "Required for authentication and security", true, true], ["Analytics", "Anonymous usage and reliability measurement", false, false], ["Marketing", "Campaign attribution on public pages", false, false]].map((item) => `<label class="preference-row"><span><strong>${item[0]}</strong><small>${item[1]}</small></span><input type="checkbox" data-cookie-toggle ${item[2] ? "checked" : ""} ${item[3] ? "disabled" : ""} /><i></i></label>`).join("")}<p class="preference-status mono" aria-live="polite">PREFERENCES STORED LOCALLY</p></div>`;

const routes = {
  "/platform": platformPage,
  "/integrations": integrationsPage,
  "/pricing": pricingPage,
  "/changelog": changelogPage,
  "/trust-center": trustPage,
  "/compliance": compliancePage,
  "/bug-bounty": bugBountyPage,
  "/responsible-disclosure": () => legalPage({ label: "RESPONSIBLE DISCLOSURE", title: "REPORT CONTROLLER ISSUES SAFELY.", key: "responsible" }),
  "/terms-of-service": () => legalPage({ label: "TERMS OF SERVICE", title: "TERMS FOR AUTHORIZED LOCAL USE.", key: "terms" }),
  "/privacy-policy": () => legalPage({ label: "PRIVACY POLICY", title: "HOW LOCAL DATA IS HANDLED.", key: "privacy" }),
  "/dpa": () => legalPage({ label: "DATA PROCESSING AGREEMENT", title: "LOCAL PROCESSING, DOCUMENTED.", key: "dpa", action: `<button class="button button-ghost page-hero-action" type="button" data-download-dpa>DOWNLOAD PDF</button><span class="download-note mono" hidden>CONNECT SIGNED PDF PACKAGE BEFORE PRODUCTION.</span>` }),
  "/cookie-policy": () => legalPage({ label: "COOKIE POLICY", title: "A SMALL, EXPLICIT FOOTPRINT.", key: "cookies", preferences: cookiePreferences }),
  "/about": aboutPage,
  "/careers": careersPage,
  "/blog": blogPage,
  "/contact": contactPage
};

export const hiddenSubpageRoutes = [
  "/pricing",
  "/changelog",
  "/trust-center",
  "/bug-bounty",
  "/responsible-disclosure",
  "/terms-of-service",
  "/privacy-policy",
  "/dpa",
  "/cookie-policy",
  "/about",
  "/careers",
  "/blog"
];

const hiddenRouteSet = new Set(hiddenSubpageRoutes);

export function renderSubpage(pathname) {
  if (hiddenRouteSet.has(pathname)) {
    if (typeof window !== "undefined") window.location.replace("/");
    return true;
  }
  const page = routes[pathname];
  if (!page) return false;
  document.querySelector("main").innerHTML = `<div class="subpage" data-route="${pathname}">${page()}</div>`;
  document.body.classList.add("is-subpage");
  return true;
}

export const subpageRoutes = Object.keys(routes);
