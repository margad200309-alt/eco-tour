/* ECU Tour: motion system.
   Lenis inertial scroll + GSAP ScrollTrigger reveals, hero headline stagger,
   magnetic CTAs, card tilt. Everything is skipped when the visitor prefers
   reduced motion; the page is complete and usable without this file. */
(() => {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const fine = matchMedia("(hover: hover) and (pointer: fine)").matches;
  const root = document.documentElement;
  if (reduce || !window.gsap) return;

  const { gsap } = window;
  if (window.ScrollTrigger) gsap.registerPlugin(window.ScrollTrigger);
  root.classList.add("motion");

  /* ---------- inertial scroll ---------- */
  let lenis = null;
  if (window.Lenis) {
    lenis = new window.Lenis({ lerp: 0.085, wheelMultiplier: 0.9, anchors: { offset: -90 } });
    window.__lenis = lenis;
    if (window.ScrollTrigger) lenis.on("scroll", window.ScrollTrigger.update);
    gsap.ticker.add(t => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
    // the off-canvas menu must not scroll the page behind it
    new MutationObserver(() => document.body.classList.contains("menu-open") ? lenis.stop() : lenis.start())
      .observe(document.body, { attributes: true, attributeFilter: ["class"] });
  }

  /* ---------- scroll reveals ---------- */
  const rv = gsap.utils.toArray(".rv");
  if (rv.length) gsap.set(rv, { autoAlpha: 0, y: 36 });
  if (!window.ScrollTrigger && rv.length) gsap.set(rv, { autoAlpha: 1, y: 0 });
  if (window.ScrollTrigger && rv.length) {
    window.ScrollTrigger.batch(rv, {
      start: "top 88%", once: true,
      onEnter: els => gsap.to(els, { autoAlpha: 1, y: 0, duration: 1.1, ease: "expo.out", stagger: 0.09, overwrite: true }),
    });
  }
  if (window.ScrollTrigger) {
    // section titles: a hairline draws in beneath them
    gsap.utils.toArray(".stitle").forEach(el => {
      gsap.fromTo(el, { "--rule": 0 }, { "--rule": 1, duration: 1.4, ease: "expo.out", scrollTrigger: { trigger: el, start: "top 85%", once: true } });
    });
  }

  /* ---------- hero: staggered headline (re-split after a language switch) ---------- */
  const h1 = document.querySelector(".lux-hero h1");
  const split = (el, animate) => {
    const words = el.textContent.trim().split(/\s+/);
    el.setAttribute("aria-label", el.textContent.trim());
    el.innerHTML = words.map(w => `<span class="w" aria-hidden="true"><span>${w.replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]))}</span></span>`).join(" ");
    const inner = el.querySelectorAll(".w > span");
    if (animate) gsap.fromTo(inner, { yPercent: 110 }, { yPercent: 0, duration: 1.3, ease: "expo.out", stagger: 0.075, delay: 0.15 });
  };
  if (h1) {
    split(h1, true);
    gsap.from(".lux-hero .hx", { autoAlpha: 0, y: 24, duration: 1.1, ease: "expo.out", stagger: 0.1, delay: 0.55 });
    let busy = false;
    new MutationObserver(() => { if (busy || h1.querySelector(".w")) return; busy = true; split(h1, true); busy = false; })
      .observe(h1, { childList: true });
    // hero content drifts up and fades as you leave it
    if (window.ScrollTrigger) gsap.to(".lux-hero .hin", { yPercent: -18, autoAlpha: 0.15, ease: "none",
      scrollTrigger: { trigger: ".lux-hero", start: "top top", end: "bottom top", scrub: true } });
  }
  const cue = document.querySelector(".scue");
  if (cue) cue.addEventListener("click", e => {
    e.preventDefault();
    const next = document.querySelector(".lux-hero + section, .lux-hero ~ section");
    if (!next) return;
    lenis ? lenis.scrollTo(next, { offset: -60, duration: 1.6 }) : next.scrollIntoView({ behavior: "smooth" });
  });

  if (!fine) return; // the rest is pointer-only

  /* ---------- magnetic CTAs ---------- */
  document.querySelectorAll(".magnetic").forEach(el => {
    const x = gsap.quickTo(el, "x", { duration: 0.6, ease: "power3.out" });
    const y = gsap.quickTo(el, "y", { duration: 0.6, ease: "power3.out" });
    el.addEventListener("pointermove", e => {
      const r = el.getBoundingClientRect();
      x((e.clientX - r.left - r.width / 2) * 0.28); y((e.clientY - r.top - r.height / 2) * 0.4);
    });
    el.addEventListener("pointerleave", () => { x(0); y(0); });
  });

  /* ---------- image cards: soft 3D tilt (cards are rendered later by site.js, so delegate) ---------- */
  const TILT = ".mcard, .tcard, .why li";
  let cur = null, rx = null, ry = null;
  document.addEventListener("pointerover", e => {
    const el = e.target.closest(TILT);
    if (!el || el === cur) return;
    cur = el;
    gsap.set(el, { transformPerspective: 900, transformStyle: "preserve-3d" });
    rx = gsap.quickTo(el, "rotationX", { duration: 0.7, ease: "power3.out" });
    ry = gsap.quickTo(el, "rotationY", { duration: 0.7, ease: "power3.out" });
  });
  document.addEventListener("pointermove", e => {
    if (!cur || !cur.contains(e.target)) return;
    const r = cur.getBoundingClientRect();
    const px = (e.clientX - r.left) / r.width - 0.5, py = (e.clientY - r.top) / r.height - 0.5;
    const k = cur.classList.contains("why") || cur.tagName === "LI" ? 3 : 6;
    rx(-py * k); ry(px * k);
  }, { passive: true });
  document.addEventListener("pointerout", e => {
    if (!cur || cur.contains(e.relatedTarget)) return;
    rx(0); ry(0); cur = null;
  });
})();
