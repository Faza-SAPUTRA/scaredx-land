import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import anime from "animejs";
import Lenis from "lenis";
import { renderSubpage } from "./pages.js";

gsap.registerPlugin(ScrollTrigger);

const currentPath = window.location.pathname.replace(/\/$/, "") || "/";
const isSubpage = currentPath !== "/" && renderSubpage(currentPath);
if (isSubpage) {
  const pageName = currentPath.slice(1).split("-").map((word) => word[0].toUpperCase() + word.slice(1)).join(" ");
  document.title = `${pageName} — ScaredX`;
}

const themeToggle = document.querySelector("[data-theme-toggle]");
const rootElement = document.documentElement;
let themeTransitionTimer;

function updateThemeToggle(theme) {
  if (!themeToggle) return;
  const light = theme === "light";
  themeToggle.setAttribute("aria-pressed", String(light));
  themeToggle.setAttribute("aria-label", light ? "Switch to dark theme" : "Switch to light theme");
  themeToggle.title = light ? "Dark theme" : "Light theme";
}

function setTheme(theme, persist = true) {
  const nextTheme = theme === "light" ? "light" : "dark";
  rootElement.classList.add("theme-transition");
  rootElement.dataset.theme = nextTheme;
  updateThemeToggle(nextTheme);
  if (persist) {
    try { localStorage.setItem("scaredx-theme", nextTheme); } catch { /* storage can be unavailable */ }
  }
  window.dispatchEvent(new CustomEvent("scaredx:themechange", { detail: { theme: nextTheme } }));
  window.clearTimeout(themeTransitionTimer);
  themeTransitionTimer = window.setTimeout(() => rootElement.classList.remove("theme-transition"), 300);
}

updateThemeToggle(rootElement.dataset.theme || "dark");
themeToggle?.addEventListener("click", () => setTheme(rootElement.dataset.theme === "light" ? "dark" : "light"));

const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const isMobile = window.matchMedia("(max-width: 900px)").matches;

// Precise inertial scrolling, synchronized with every ScrollTrigger scene.
let lenis;
if (!reducedMotion) {
  lenis = new Lenis({
    duration: 1.05,
    easing: (value) => Math.min(1, 1.001 - Math.pow(2, -10 * value)),
    smoothWheel: true,
    wheelMultiplier: 0.82,
    touchMultiplier: 1.05
  });
  lenis.on("scroll", ScrollTrigger.update);
  gsap.ticker.add((time) => lenis.raf(time * 1000));
  gsap.ticker.lagSmoothing(0);

  document.querySelectorAll('a[href^="#"]').forEach((link) => {
    link.addEventListener("click", (event) => {
      const target = link.getAttribute("href");
      if (!target || target === "#") return;
      event.preventDefault();
      lenis.scrollTo(target, { offset: -68, duration: 1.15 });
    });
  });
}

// Mechanical, skippable boot sequence.
const preloader = document.querySelector("#preloader");
const bootTitle = document.querySelector("#bootTitle");
const bootLog = document.querySelector("#bootLog");
const skipLoad = document.querySelector("#skipLoad");
let loadComplete = false;
document.body.classList.add("loading");
gsap.set(".headline-line > span", { yPercent: 112, y: 0 });

const bootMessages = [
  "[OK] loading targeted capture service",
  "[OK] mounting local profile settings",
  "[OK] establishing Arduino HID route",
  "[READY] controller core online"
];

function revealPage() {
  if (loadComplete) return;
  loadComplete = true;
  document.body.classList.remove("loading");
  gsap.to(preloader, {
    yPercent: -100,
    duration: reducedMotion ? 0.01 : 0.6,
    ease: "power3.inOut",
    onComplete: () => {
      preloader.remove();
      animateHero();
    }
  });
}

function runBoot() {
  if (reducedMotion) {
    revealPage();
    return;
  }
  anime({
    targets: { progress: 0 },
    progress: [0, "INITIALIZING SCAREDX_CORE...".length],
    round: 1,
    duration: 680,
    easing: "linear",
    update(anim) {
      const length = Math.round(anim.animations[0].currentValue);
      bootTitle.textContent = "INITIALIZING SCAREDX_CORE...".slice(0, length);
    },
    complete() {
      bootLog.innerHTML = bootMessages.map((message) => `<p>${message}</p>`).join("");
      anime({
        targets: "#bootLog p",
        opacity: [0, 1],
        translateY: [4, 0],
        delay: anime.stagger(130),
        duration: 260,
        easing: "easeOutExpo",
        complete: () => window.setTimeout(revealPage, 320)
      });
    }
  });
}

skipLoad.addEventListener("click", revealPage);
window.addEventListener("wheel", revealPage, { once: true, passive: true });
window.addEventListener("touchmove", revealPage, { once: true, passive: true });
runBoot();

function animateHero() {
  const timeline = gsap.timeline({ defaults: { ease: "power3.out" } });
  timeline
    .to(".headline-line > span", { yPercent: 0, duration: reducedMotion ? 0 : 0.9, stagger: 0.08 })
    .fromTo(".hero-reveal", { opacity: 0, y: 15 }, { opacity: 1, y: 0, duration: 0.65, stagger: 0.1 }, "-=.45");
}

// Gameplay replaces the wireframe backgrounds without entering the critical load path.
const gameplayVideoUrl = new URL("../sigma dua.mp4", import.meta.url).href;
const gameplayBackgrounds = [...document.querySelectorAll("[data-gameplay-background]")];
const heroBackground = document.querySelector('[data-gameplay-background="hero"]');

function loadGameplayBackground(background) {
  const video = background?.querySelector("video");
  if (!video || video.dataset.loaded) return;
  video.dataset.loaded = "true";
  video.defaultMuted = true;
  video.muted = true;
  video.volume = 0;
  video.controls = false;
  video.disablePictureInPicture = true;
  video.src = gameplayVideoUrl;

  const enforceMuted = () => {
    if (!video.muted) video.muted = true;
    if (video.volume !== 0) video.volume = 0;
  };
  video.addEventListener("volumechange", enforceMuted);
  video.addEventListener("canplay", () => {
    enforceMuted();
    background.classList.add("ready");
    video.play().catch(() => {});
    gsap.fromTo(background, { scale: background.dataset.gameplayBackground === "hero" ? 1.08 : 1.055 }, { scale: 1, duration: background.dataset.gameplayBackground === "hero" ? 1.8 : 1.55, ease: "power3.out" });
  }, { once: true });
  video.load();
}

if (reducedMotion) {
  gameplayBackgrounds.forEach((background) => {
    const video = background.querySelector("video");
    video?.removeAttribute("autoplay");
    video?.pause();
  });
} else {
  const deferHeroVideo = () => {
    if ("requestIdleCallback" in window) window.requestIdleCallback(() => loadGameplayBackground(heroBackground), { timeout: 1200 });
    else window.setTimeout(() => loadGameplayBackground(heroBackground), 280);
  };
  if (document.readyState === "complete") deferHeroVideo();
  else window.addEventListener("load", deferHeroVideo, { once: true });

  const ctaVideo = document.querySelector('[data-gameplay-background="cta"]');
  if (ctaVideo) {
    const observer = new IntersectionObserver((entries) => {
      if (!entries.some((entry) => entry.isIntersecting)) return;
      loadGameplayBackground(ctaVideo);
      observer.disconnect();
    }, { rootMargin: "360px 0px" });
    observer.observe(ctaVideo);
  }
}

// Attack-chain scroll narrative.
const attackStepButtons = [...document.querySelectorAll(".attack-steps button")];
const attackStage = document.querySelector(".attack-stage");
const attackStageCopy = [
  ["STAGE 01 / 04", "CAPTURE INPUT"],
  ["STAGE 02 / 04", "COLOR DETECTION"],
  ["STAGE 03 / 04", "COORDINATE SMOOTHING"],
  ["STAGE 04 / 04", "HARDWARE OUTPUT"]
];
let activeAttackStage = -1;
function setAttackStage(index) {
  if (index === activeAttackStage) return;
  activeAttackStage = index;
  attackStepButtons.forEach((button, buttonIndex) => button.classList.toggle("active", buttonIndex === index));
  if (!attackStage) return;
  const [label, title] = attackStageCopy[index];
  attackStage.querySelector("span").textContent = label;
  const stageTitle = attackStage.querySelector("strong");
  gsap.to(stageTitle, {
    opacity: 0,
    y: -5,
    duration: 0.12,
    onComplete: () => {
      stageTitle.textContent = title;
      gsap.fromTo(stageTitle, { opacity: 0, y: 6 }, { opacity: 1, y: 0, duration: 0.28, ease: "power3.out" });
    }
  });
}
setAttackStage(0);

attackStepButtons.forEach((button) => {
  button.addEventListener("click", () => {
    const index = Number(button.dataset.step);
    const section = document.querySelector(".attack-section");
    const destination = section.offsetTop + (index / 3) * (section.offsetHeight - window.innerHeight);
    if (lenis) lenis.scrollTo(destination, { duration: 1.15 });
    else window.scrollTo({ top: destination, behavior: reducedMotion ? "auto" : "smooth" });
  });
});

if (document.querySelector(".attack-section") && !isMobile && !reducedMotion) {
  [".line-one", ".line-two"].forEach((selector) => {
    const path = document.querySelector(selector);
    const length = path.getTotalLength();
    gsap.set(path, { strokeDasharray: length, strokeDashoffset: length });
  });
  const attackTimeline = gsap.timeline({
    scrollTrigger: {
      trigger: ".attack-section",
      start: "top top",
      end: "bottom bottom",
      scrub: 0.65,
      onUpdate: (self) => setAttackStage(Math.min(3, Math.floor(self.progress * 4)))
    }
  });
  attackTimeline
    .fromTo(".node-one", { opacity: 0, scale: 0.35, transformOrigin: "center" }, { opacity: 1, scale: 1, duration: 0.55, ease: "expo.out" })
    .to(".line-one", { opacity: 1, strokeDashoffset: 0, duration: 1 })
    .fromTo(".node-two", { opacity: 0, scale: 0.35, transformOrigin: "center" }, { opacity: 1, scale: 1, duration: 0.5 }, "-=.3")
    .to(".attack-visual svg", { rotateY: -12, rotateX: 4, scale: 1.08, xPercent: -2, transformOrigin: "center", duration: 1 })
    .to(".line-two", { opacity: 1, strokeDashoffset: 0, duration: 1 })
    .fromTo(".node-three", { opacity: 0, scale: 0.35, transformOrigin: "center" }, { opacity: 1, scale: 1, duration: 0.5 }, "-=.3")
    .to(".attack-visual svg", { rotateY: 7, rotateX: -2, scale: 1.13, xPercent: 1, duration: 0.8 })
    .to(".attack-node .pulse", { scale: 1.5, opacity: 0, transformOrigin: "center", duration: 0.35 })
    .to(".resolved-mark", { opacity: 1, scale: 1.15, transformOrigin: "center", duration: 0.3 })
    .to([".node-three", ".line-two"], { opacity: 0.16, duration: 0.25 }, "<")
    .to(".attack-visual svg", { rotateY: 0, rotateX: 0, scale: .92, xPercent: 0, duration: 0.55 }, "<")
    .to(".attack-result", { opacity: 1, y: -8, duration: 0.4 });
  gsap.to(".attack-progress i", {
    width: "100%",
    ease: "none",
    scrollTrigger: { trigger: ".attack-section", start: "top top", end: "bottom bottom", scrub: true }
  });
}

// Scroll choreography across the full page. Every major section earns its arrival.
if (!reducedMotion) {
  if (document.querySelector(".hero")) {
    gsap.timeline({ scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: 0.8 } })
      .to(".headline-line:nth-child(1) > span", { xPercent: -5, ease: "none" }, 0)
      .to(".headline-line:nth-child(2) > span", { xPercent: 5, ease: "none" }, 0)
      .to(".hero-foot", { y: -55, opacity: 0.2, ease: "none" }, 0)
      .to(".gameplay-background-hero", { scale: 1.06, opacity: 0.76, ease: "none" }, 0)
      .to(".scroll-cue", { opacity: 0, y: 28, ease: "none" }, 0);
  }

  document.querySelectorAll(".section-heading").forEach((heading) => {
    const headingTitle = heading.querySelector("h2");
    const headingMeta = [...heading.children].filter((child) => child !== headingTitle);
    const timeline = gsap.timeline({ scrollTrigger: { trigger: heading, start: "top 84%", toggleActions: "play none none reverse" } });
    timeline
      .from(heading, { "--lineReveal": 0, duration: 0.8, ease: "power3.out" })
      .from(headingTitle, { clipPath: "inset(0 0 100% 0)", yPercent: 45, duration: 0.85, ease: "power3.out" }, 0)
      .from(headingMeta, { opacity: 0, y: 18, stagger: 0.08, duration: 0.55 }, 0.14);
  });

  if (document.querySelector(".capability-layout")) gsap.from(".terminal-panel", { opacity: 0, xPercent: -8, rotateY: 5, duration: 1, ease: "power3.out", scrollTrigger: { trigger: ".capability-layout", start: "top 78%" } });
  document.querySelectorAll(".capability-list article").forEach((article) => {
    gsap.fromTo(article, { opacity: 0.12, x: 54 }, {
      opacity: 1,
      x: 0,
      duration: 0.7,
      ease: "power3.out",
      scrollTrigger: { trigger: article, start: "top 84%", end: "bottom 35%", toggleActions: "play none none reverse" }
    });
  });

  if (document.querySelector(".metrics")) gsap.from(".metrics > div", { opacity: 0, y: 60, stagger: 0.13, duration: 0.85, ease: "power3.out", scrollTrigger: { trigger: ".metrics", start: "top 80%" } });
  if (document.querySelector(".proof-quote")) gsap.from(".proof-quote", { opacity: 0, clipPath: "inset(0 0 100% 0)", y: 35, duration: 1, ease: "power3.out", scrollTrigger: { trigger: ".proof-quote", start: "top 86%" } });

  if (document.querySelector(".pricing-head")) gsap.from(".pricing-head > *", { opacity: 0, y: 30, stagger: 0.1, duration: 0.7, ease: "power3.out", scrollTrigger: { trigger: ".pricing-head", start: "top 82%" } });
  if (document.querySelector(".plans")) gsap.from(".plan", { opacity: 0, y: 75, rotateX: 7, stagger: 0.13, duration: 0.9, transformOrigin: "top", ease: "power3.out", scrollTrigger: { trigger: ".plans", start: "top 82%" } });

  if (document.querySelector(".integration-strip")) gsap.from(".integration-strip article", { opacity: 0, y: 55, rotateY: -5, stagger: 0.14, duration: 0.85, ease: "power3.out", scrollTrigger: { trigger: ".integration-strip", start: "top 82%" } });
  if (document.querySelector(".faq-heading")) gsap.from(".faq-heading > *", { opacity: 0, y: 28, stagger: 0.1, duration: 0.75, ease: "power3.out", scrollTrigger: { trigger: ".faq-heading", start: "top 85%" } });
  if (document.querySelector(".faq-list")) gsap.from(".faq-item", { opacity: 0, x: (index) => index % 2 ? 35 : -35, stagger: 0.07, duration: 0.65, ease: "power3.out", scrollTrigger: { trigger: ".faq-list", start: "top 84%" } });

  if (document.querySelector(".final-cta")) gsap.timeline({ scrollTrigger: { trigger: ".final-cta", start: "top 72%", toggleActions: "play none none reverse" } })
      .from(".final-inner .eyebrow", { opacity: 0, y: 16, duration: 0.5 })
      .from(".final-inner h2", { clipPath: "inset(0 0 100% 0)", yPercent: 35, duration: 1, ease: "power3.out" }, 0.08)
      .from(".final-inner .button", { opacity: 0, y: 22, duration: 0.55 }, "-=.35");
  gsap.from(".footer-links > div", { opacity: 0, y: 28, stagger: 0.1, duration: 0.7, scrollTrigger: { trigger: ".site-footer", start: "top 88%" } });
}

// Repeating terminal trace.
const terminalRows = [...document.querySelectorAll("#terminalLines p")];
let terminalIndex = 0;
function cycleTerminal() {
  terminalRows.forEach((row, index) => row.classList.toggle("active", index <= terminalIndex));
  terminalIndex = (terminalIndex + 1) % terminalRows.length;
}
if (terminalRows.length) {
  terminalRows[0].classList.add("active");
  if (!reducedMotion) window.setInterval(cycleTerminal, 780);
}

// Count-up metrics, once, when the live-dashboard band enters view.
document.querySelectorAll(".metric").forEach((metric) => {
  const target = Number(metric.dataset.value);
  const prefix = metric.dataset.prefix || "";
  const suffix = metric.dataset.suffix || "";
  const value = { current: 0 };
  ScrollTrigger.create({
    trigger: metric,
    start: "top 88%",
    once: true,
    onEnter: () => anime({
      targets: value,
      current: target,
      round: 1,
      duration: reducedMotion ? 1 : 1400,
      easing: "easeOutExpo",
      update: () => { metric.textContent = `${prefix}${value.current.toLocaleString()}${suffix}`; }
    })
  });
});

// Monthly/lifetime billing is real state, with rolling figures.
const billing = document.querySelector(".billing-toggle");
let billingMode = "monthly";
function setBilling(mode) {
  if (!billing) return;
  if (mode === billingMode) return;
  billingMode = mode;
  const lifetime = mode === "lifetime";
  billing.classList.toggle("lifetime", lifetime);
  document.querySelector(".plans").classList.toggle("lifetime-on", lifetime);
  billing.querySelectorAll("[data-mode]").forEach((button) => {
    const active = button.dataset.mode === mode;
    button.classList.toggle("active", active);
    button.setAttribute("aria-pressed", String(active));
  });
  document.querySelectorAll(".price:not(.contact)").forEach((price) => {
    const value = Number(price.dataset[mode]);
    const number = price.querySelector("strong");
    const detail = price.querySelector("small");
    const state = { value: Number(number.textContent.replace(/,/g, "")) || 0 };
    anime({
      targets: state,
      value,
      round: 1,
      duration: reducedMotion ? 1 : 620,
      easing: "easeOutExpo",
      update: () => { number.textContent = state.value.toLocaleString(); }
    });
    detail.innerHTML = lifetime ? "ONE-TIME<br />PERPETUAL" : "/MO<br />BILLED MONTHLY";
  });
}
if (billing) {
  billing.querySelectorAll("[data-mode]").forEach((button) => button.addEventListener("click", () => setBilling(button.dataset.mode)));
  billing.querySelector(".toggle-track").addEventListener("click", () => setBilling(billingMode === "monthly" ? "lifetime" : "monthly"));
}

// Accessible FAQ accordion with GSAP height and clip reveals.
document.querySelectorAll(".faq-item").forEach((item) => {
  const button = item.querySelector("button");
  const answer = item.querySelector(".faq-answer");
  const copy = answer.querySelector("p");
  button.addEventListener("click", () => {
    const willOpen = !item.classList.contains("open");
    document.querySelectorAll(".faq-item.open").forEach((openItem) => {
      if (openItem === item) return;
      openItem.classList.remove("open");
      openItem.querySelector("button").setAttribute("aria-expanded", "false");
      gsap.to(openItem.querySelector(".faq-answer"), { height: 0, duration: 0.35, ease: "power3.inOut" });
    });
    item.classList.toggle("open", willOpen);
    button.setAttribute("aria-expanded", String(willOpen));
    gsap.to(answer, { height: willOpen ? "auto" : 0, duration: reducedMotion ? 0 : 0.45, ease: "power3.inOut" });
    gsap.to(copy, { clipPath: willOpen ? "inset(0 0 0% 0)" : "inset(0 0 100% 0)", duration: reducedMotion ? 0 : 0.35, delay: willOpen ? 0.12 : 0, ease: "power3.out" });
  });
});

// Terminal-style button scramble, keeping the original accessible label intact.
const glyphs = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_";
document.querySelectorAll(".scramble").forEach((element) => {
  element.setAttribute("aria-label", element.dataset.label);
  element.addEventListener("mouseenter", () => {
    const finalText = element.dataset.label;
    const state = { progress: 0 };
    anime.remove(state);
    anime({
      targets: state,
      progress: finalText.length,
      round: 1,
      duration: 440,
      easing: "easeOutExpo",
      update: () => {
        element.textContent = finalText.split("").map((char, index) => {
          if (char === " ") return " ";
          return index < state.progress ? char : glyphs[Math.floor(Math.random() * glyphs.length)];
        }).join("");
      },
      complete: () => { element.textContent = finalText; }
    });
  });
});

// Shared interior-page behavior.
document.querySelectorAll("[data-page-terminal]").forEach((panel) => {
  const rows = [...panel.querySelectorAll(".terminal-lines p")];
  if (reducedMotion) {
    rows.forEach((row) => row.classList.add("active"));
    return;
  }
  ScrollTrigger.create({
    trigger: panel,
    start: "top 78%",
    once: true,
    onEnter: () => rows.forEach((row, index) => window.setTimeout(() => row.classList.add("active"), index * 210))
  });
});

if (!reducedMotion) {
  document.querySelectorAll("[data-reveal-row], .directory-group, .job-row, .post-list article").forEach((element, index) => {
    gsap.from(element, {
      opacity: 0,
      y: 34,
      duration: 0.7,
      delay: (index % 4) * 0.035,
      ease: "power3.out",
      scrollTrigger: { trigger: element, start: "top 90%", toggleActions: "play none none reverse" }
    });
  });
  if (document.querySelector(".page-hero")) {
    gsap.timeline({ scrollTrigger: { trigger: ".page-hero", start: "top top", end: "bottom top", scrub: 0.7 } })
      .to(".page-hero-inner", { y: -70, opacity: 0.2, ease: "none" }, 0)
      .to(".page-orbit", { scale: 1.18, rotate: 38, opacity: 0.15, ease: "none" }, 0);
  }
}

document.querySelectorAll("[data-filter-input]").forEach((input) => {
  const scope = input.closest("section") || document;
  const rows = [...scope.querySelectorAll("[data-filter-row]")];
  const empty = scope.querySelector("[data-filter-empty]");
  input.addEventListener("input", () => {
    const query = input.value.trim().toLowerCase();
    let visible = 0;
    rows.forEach((row) => {
      const match = (row.dataset.search || row.textContent).toLowerCase().includes(query);
      row.hidden = !match;
      if (match) visible += 1;
    });
    scope.querySelectorAll("[data-filter-group]").forEach((group) => {
      group.hidden = ![...group.querySelectorAll("[data-filter-row]")].some((row) => !row.hidden);
    });
    if (empty) empty.hidden = visible !== 0;
    ScrollTrigger.refresh();
  });
});

document.querySelectorAll("[data-blog-filter]").forEach((button) => {
  button.addEventListener("click", () => {
    const filter = button.dataset.blogFilter;
    document.querySelectorAll("[data-blog-filter]").forEach((candidate) => {
      const active = candidate === button;
      candidate.classList.toggle("active", active);
      candidate.setAttribute("aria-selected", String(active));
    });
    document.querySelectorAll("[data-post]").forEach((post) => {
      post.hidden = filter !== "ALL" && post.dataset.category !== filter;
    });
    ScrollTrigger.refresh();
  });
});

function closeModal(modal) {
  gsap.to(modal, {
    opacity: 0,
    duration: reducedMotion ? 0 : 0.22,
    onComplete: () => {
      modal.classList.remove("open");
      modal.setAttribute("aria-hidden", "true");
    }
  });
}

document.querySelectorAll("[data-modal-open]").forEach((button) => {
  button.addEventListener("click", () => {
    const modal = document.getElementById(button.dataset.modalOpen);
    if (!modal) return;
    modal.classList.add("open");
    modal.setAttribute("aria-hidden", "false");
    gsap.fromTo(modal, { opacity: 0 }, { opacity: 1, duration: reducedMotion ? 0 : 0.3 });
    gsap.fromTo(modal.querySelector(".request-modal"), { scale: .96, y: 15 }, { scale: 1, y: 0, duration: reducedMotion ? 0 : 0.4, ease: "power3.out" });
    modal.querySelector("input, textarea")?.focus();
  });
});

document.querySelectorAll(".modal-backdrop").forEach((modal) => {
  modal.querySelector("[data-modal-close]")?.addEventListener("click", () => closeModal(modal));
  modal.addEventListener("click", (event) => { if (event.target === modal) closeModal(modal); });
  modal.querySelector("[data-modal-form]")?.addEventListener("submit", (event) => {
    event.preventDefault();
    const status = modal.querySelector(".form-status");
    status.textContent = "REQUEST RECORDED — AN ENGINEER WILL RESPOND";
    gsap.fromTo(status, { opacity: 0, y: 5 }, { opacity: 1, y: 0, duration: 0.35 });
    event.currentTarget.reset();
  });
});

document.querySelector("[data-contact-form]")?.addEventListener("submit", (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  const status = form.querySelector(".form-status");
  status.textContent = "MESSAGE QUEUED — EXPECT A RESPONSE WITHIN ONE BUSINESS DAY";
  gsap.fromTo(status, { opacity: 0, y: 6 }, { opacity: 1, y: 0, duration: reducedMotion ? 0 : 0.4 });
  form.reset();
});

document.querySelector("[data-download-dpa]")?.addEventListener("click", (event) => {
  const note = event.currentTarget.parentElement.querySelector(".download-note");
  note.hidden = false;
  gsap.fromTo(note, { opacity: 0 }, { opacity: 1, duration: 0.3 });
});

document.querySelectorAll("[data-cookie-toggle]").forEach((toggle) => {
  const stored = localStorage.getItem(`scaredx-cookie-${toggle.closest("label").querySelector("strong").textContent.toLowerCase()}`);
  if (stored !== null && !toggle.disabled) toggle.checked = stored === "true";
  toggle.addEventListener("change", () => {
    const key = toggle.closest("label").querySelector("strong").textContent.toLowerCase();
    localStorage.setItem(`scaredx-cookie-${key}`, String(toggle.checked));
    const status = document.querySelector(".preference-status");
    if (status) {
      status.textContent = "PREFERENCES UPDATED — STORED LOCALLY";
      gsap.fromTo(status, { opacity: 0 }, { opacity: 1, duration: 0.3 });
    }
  });
});

document.querySelectorAll(".cert-tags span").forEach((tag) => {
  tag.addEventListener("mouseenter", () => anime({ targets: tag, scale: 1.025, duration: 220, easing: "easeOutExpo" }));
  tag.addEventListener("mouseleave", () => anime({ targets: tag, scale: 1, duration: 300, easing: "easeOutExpo" }));
});

document.querySelectorAll("[data-legal-section]").forEach((section, index) => {
  ScrollTrigger.create({
    trigger: section,
    start: "top 38%",
    end: "bottom 38%",
    onToggle: (self) => {
      if (!self.isActive) return;
      document.querySelectorAll(".legal-toc a").forEach((link, linkIndex) => link.classList.toggle("active", linkIndex === index));
    }
  });
});

const changelogEntries = [...document.querySelectorAll(".changelog-list article")];
const versionNav = document.querySelector(".version-nav");
if (versionNav && changelogEntries.length) {
  const versionLinks = [...versionNav.querySelectorAll("a")];
  const setActiveVersion = (index) => {
    versionLinks.forEach((link, linkIndex) => link.classList.toggle("active", linkIndex === index));
  };

  changelogEntries.forEach((entry, index) => {
    ScrollTrigger.create({
      trigger: entry,
      start: "top 42%",
      end: "bottom 42%",
      onEnter: () => setActiveVersion(index),
      onEnterBack: () => setActiveVersion(index)
    });
  });

  ScrollTrigger.create({
    trigger: ".changelog-list",
    start: "top 42%",
    end: "bottom 42%",
    scrub: true,
    onUpdate: (self) => versionNav.style.setProperty("--version-progress", `${Math.round(self.progress * 100)}%`)
  });
}

const activeNav = document.querySelector(`.site-header nav a[href="${currentPath}"]`);
if (activeNav) activeNav.classList.add("active");

// Small physical responses make the interface feel operated, not merely viewed.
if (!reducedMotion && !isMobile) {
  document.querySelectorAll(".button").forEach((button) => {
    button.addEventListener("pointermove", (event) => {
      const bounds = button.getBoundingClientRect();
      const x = (event.clientX - bounds.left - bounds.width / 2) * 0.12;
      const y = (event.clientY - bounds.top - bounds.height / 2) * 0.18;
      gsap.to(button, { x, y, duration: 0.28, ease: "power3.out" });
    });
    button.addEventListener("pointerleave", () => gsap.to(button, { x: 0, y: 0, duration: 0.55, ease: "power3.out" }));
  });

  document.querySelectorAll(".plan, .integration-strip article").forEach((panel) => {
    panel.addEventListener("pointermove", (event) => {
      const bounds = panel.getBoundingClientRect();
      const rotateY = ((event.clientX - bounds.left) / bounds.width - 0.5) * 3;
      const rotateX = ((event.clientY - bounds.top) / bounds.height - 0.5) * -3;
      gsap.to(panel, { rotateX, rotateY, transformPerspective: 900, duration: 0.45, ease: "power3.out" });
    });
    panel.addEventListener("pointerleave", () => gsap.to(panel, { rotateX: 0, rotateY: 0, duration: 0.7, ease: "power3.out" }));
  });
}

// Compact mobile navigation.
const menuButton = document.querySelector(".menu-button");
menuButton.addEventListener("click", () => {
  const header = document.querySelector(".site-header");
  const isOpen = header.classList.toggle("nav-open");
  menuButton.setAttribute("aria-expanded", String(isOpen));
});

window.addEventListener("load", () => ScrollTrigger.refresh());
