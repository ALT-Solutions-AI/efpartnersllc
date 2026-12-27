// Keep relative links usable when the concept is opened straight from a folder.
if (location.protocol === "file:") {
  for (const link of document.links) {
    const url = new URL(link.href);
    if (url.protocol === "file:" && url.pathname.endsWith("/")) {
      url.pathname += "index.html";
      link.href = url.href;
    }
  }
}

const header = document.querySelector(".masthead");
const mast = header.querySelector(".mast-inner");
const menu = mast.querySelector(".menu-toggle");
const nav = mast.querySelector("nav");
const desktop = matchMedia("(min-width: 961px)");

// A single rule travels between links and returns to the current section.
function markSection(link) {
  if (!desktop.matches) return;
  link ||= nav.querySelector("a:focus-visible") || nav.querySelector("a[aria-current]:not(.mobile-only)");
  if (link) nav.style.setProperty("--mark-left", link.offsetLeft + "px");
  nav.style.setProperty("--mark-width", (link?.offsetWidth || 0) + "px");
  nav.classList.add("tracking");
}

nav.addEventListener("pointerover", event => {
  if (event.target.matches("a")) markSection(event.target);
});
nav.addEventListener("pointerleave", () => markSection());
nav.addEventListener("focusin", event => markSection(event.target));
nav.addEventListener("focusout", event => {
  if (!nav.contains(event.relatedTarget)) markSection(nav.querySelector("a:hover"));
});
if ("ResizeObserver" in window) {
  new ResizeObserver(() => markSection(nav.querySelector("a:hover"))).observe(nav);
}

function setMenu(open) {
  mast.classList.toggle("open", open);
  menu.setAttribute("aria-expanded", String(open));
  menu.querySelector("span").textContent = open ? "Close" : "Menu";
}

menu.addEventListener("click", () => {
  const open = !mast.classList.contains("open");
  setMenu(open);
  if (open) {
    nav.scrollTop = 0;
    nav.querySelector("a").focus({ preventScroll: true });
  }
});
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && mast.classList.contains("open")) {
    setMenu(false);
    menu.focus({ preventScroll: true });
  }
});
document.addEventListener("click", event => {
  if (!mast.contains(event.target) || event.target.closest("a")) setMenu(false);
});
mast.addEventListener("focusout", event => {
  if (event.relatedTarget && !mast.contains(event.relatedTarget)) setMenu(false);
});
desktop.addEventListener("change", () => {
  setMenu(false);
  markSection();
});
window.addEventListener("pageshow", () => setMenu(false));

function startFilm(video) {
  const toggle = document.querySelector(".film-toggle");
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const saveData = navigator.connection?.saveData;
  if (!video.canPlayType("video/mp4")) return;
  let enabled = !motion.matches && !saveData;
  let visible = false;

  function reflectPlayback() {
    const paused = video.paused;
    toggle.classList.toggle("paused", paused);
    toggle.setAttribute("aria-label", paused ? "Play background video" : "Pause background video");
  }

  function sync() {
    if (!visible || !enabled || document.hidden) {
      video.pause();
      return;
    }
    if (!video.src) {
      video.muted = true;
      video.src = matchMedia("(max-width: 720px)").matches ? video.dataset.small : video.dataset.wide;
    }
    video.play().catch(error => {
      if (error.name !== "AbortError") enabled = false;
      reflectPlayback();
    });
  }

  video.addEventListener("timeupdate", () => {
    if (video.duration && !motion.matches) {
      toggle.style.setProperty("--remaining", 1 - video.currentTime / video.duration);
    }
  });
  video.addEventListener("playing", () => {
    video.classList.add("ready");
    reflectPlayback();
  });
  video.addEventListener("pause", reflectPlayback);
  video.addEventListener("error", () => {
    enabled = false;
    video.classList.remove("ready");
    toggle.hidden = true;
  });
  toggle.addEventListener("click", () => {
    enabled = video.paused;
    sync();
  });
  motion.addEventListener("change", () => {
    if (motion.matches) {
      enabled = false;
      sync();
    }
  });
  document.addEventListener("visibilitychange", sync);
  // A strip of film hidden behind the sticky header is no longer in view.
  let visibility;
  function watchFilm() {
    visibility?.disconnect();
    visibility = new IntersectionObserver(([entry]) => {
      visible = entry.intersectionRatio >= .01;
      sync();
    }, { threshold: .01, rootMargin: `-${header.offsetHeight}px 0px 0px` });
    visibility.observe(video);
  }
  if ("ResizeObserver" in window) new ResizeObserver(watchFilm).observe(header);
  else watchFilm();
  toggle.hidden = false;
}

const film = document.getElementById("austin-film");
if (film && "IntersectionObserver" in window) {
  // Give the responsive poster priority over the larger background film.
  const poster = film.previousElementSibling.querySelector("img");
  if (poster.complete) startFilm(film);
  else {
    poster.addEventListener("load", () => startFilm(film), { once: true });
    poster.addEventListener("error", () => startFilm(film), { once: true });
  }
}

function startCarousel(section, show, controls) {
  const stage = section.querySelector(".quote-stage, .agent-stage");
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const interval = 8000;
  let visible = false;
  let gesture = null;
  let timer;

  function step(direction) {
    const current = controls.findIndex(button => button.getAttribute("aria-pressed") === "true");
    const next = (current + direction + controls.length) % controls.length;
    show(controls[next].dataset.show);
  }

  function schedule() {
    clearTimeout(timer);
    // Let visitors follow a focused profile link before changing its destination.
    const playing = visible && !reducedMotion.matches && !document.hidden &&
      !gesture && !stage.contains(document.activeElement);
    section.classList.toggle("playing", playing);
    stage.setAttribute("aria-live", playing ? "off" : "polite");
    if (playing) {
      timer = setTimeout(() => {
        step(1);
        schedule();
      }, interval);
    }
  }

  section.style.setProperty("--duration", interval + "ms");
  for (const button of controls) button.addEventListener("click", schedule);
  stage.addEventListener("focusin", schedule);
  stage.addEventListener("focusout", () => requestAnimationFrame(schedule));
  section.addEventListener("keydown", event => {
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    event.preventDefault();
    step(event.key === "ArrowRight" ? 1 : -1);
    section.querySelector('[aria-pressed="true"]').focus({ preventScroll: true });
    schedule();
  });

  // Keep vertical scrolling and pinch zoom native while tracking a horizontal swipe.
  stage.addEventListener("pointerdown", event => {
    if (!event.isPrimary || event.button !== 0 || event.target.closest("a")) return;
    gesture = { id: event.pointerId, x: event.clientX, y: event.clientY };
    stage.setPointerCapture(event.pointerId);
    schedule();
  });
  stage.addEventListener("pointermove", event => {
    if (event.pointerId !== gesture?.id || reducedMotion.matches) return;
    const dx = event.clientX - gesture.x;
    if (Math.abs(dx) > Math.abs(event.clientY - gesture.y)) {
      stage.style.translate = Math.max(-38, Math.min(38, dx * .24)) + "px";
    }
  });
  stage.addEventListener("pointerup", event => {
    if (event.pointerId !== gesture?.id) return;
    const dx = event.clientX - gesture.x;
    const dy = event.clientY - gesture.y;
    if (Math.abs(dx) > Math.max(38, Math.abs(dy) * 1.25)) {
      step(dx < 0 ? 1 : -1);
    }
  });
  stage.addEventListener("lostpointercapture", event => {
    if (event.pointerId !== gesture?.id) return;
    gesture = null;
    stage.style.removeProperty("translate");
    schedule();
  });

  const observer = new IntersectionObserver(([entry]) => {
    visible = entry.intersectionRatio >= .35;
    schedule();
  }, { threshold: .35 });
  observer.observe(stage);
  reducedMotion.addEventListener("change", schedule);
  document.addEventListener("visibilitychange", schedule);
  window.addEventListener("pagehide", () => clearTimeout(timer));
  window.addEventListener("pageshow", schedule);
}

for (const section of document.querySelectorAll("[data-switcher]")) {
  const controls = Array.from(section.querySelectorAll("[data-show]"));
  const panels = section.querySelectorAll("[data-panel]");
  panels[0].parentElement.classList.add("switching");
  function show(name) {
    for (const panel of panels) panel.hidden = panel.dataset.panel !== name;
    for (const control of controls) {
      control.setAttribute("aria-pressed", String(control.dataset.show === name));
    }
  }
  for (const control of controls) {
    control.addEventListener("click", () => show(control.dataset.show));
  }
  show(controls[0].dataset.show);
  if (section.hasAttribute("data-cycle")) startCarousel(section, show, controls);
}

function openLinkedPlan() {
  const panel = document.getElementById(location.hash.slice(1));
  if (!panel?.classList.contains("plan-detail")) return;
  panel.open = true;
  panel.scrollIntoView({ block: "start", behavior: "instant" });
}
openLinkedPlan();
window.addEventListener("hashchange", openLinkedPlan);

for (const form of document.querySelectorAll(".inquiry")) {
  const topic = form.querySelector("select");
  const plan = new URLSearchParams(location.search).get("plan");
  if (topic) {
    const heading = form.closest(".contact-form").querySelector("h2,h3");
    const city = form.querySelector("[name=location]");
    const label = form.querySelector(".message-label");
    const messages = {
      general: ["How can we help?", "Message"],
      coverage: ["Explore coverage", "Which plans would you like to discuss?"],
      careers: ["Talk with recruiting", "What interests you about joining us?"],
      policy: ["Existing policy", "How can we help? Please omit policy numbers."],
      premium: ["Return of premium", "What would you like to know about this feature?"]
    };
    function adapt() {
      const choice = topic.value;
      const selected = topic.selectedOptions[0].text.toLowerCase();
      const [title, prompt] = messages[choice] || ["Ask about " + selected, "Your question about this plan"];
      heading.textContent = title;
      label.textContent = prompt;
      city.disabled = city.closest("label").hidden = choice !== "careers";
      city.required = !city.disabled;
    }
    if (plan && Array.from(topic.options).some(option => option.value === plan)) topic.value = plan;
    adapt();
    topic.addEventListener("change", adapt);
    form.addEventListener("reset", () => queueMicrotask(adapt));
    window.addEventListener("pageshow", adapt);
  }
  const submit = form.querySelector('[type="submit"]');
  const review = form.querySelector(".review");
  const list = review.querySelector("dl");
  const fields = form.querySelectorAll("input,select,textarea");
  submit.disabled = false;

  form.addEventListener("submit", event => {
    event.preventDefault();
    list.replaceChildren();
    for (const field of fields) {
      if (field.disabled) continue;
      if (!field.value.trim()) {
        field.setCustomValidity("Please enter a value.");
        field.reportValidity();
        field.addEventListener("input", () => field.setCustomValidity(""), { once: true });
        return;
      }
      const title = document.createElement("dt");
      title.textContent = field.labels[0].firstChild.textContent;
      const value = document.createElement("dd");
      value.textContent = field === topic ? topic.selectedOptions[0].textContent : field.value.trim();
      list.append(title, value);
    }
    form.classList.add("reviewing");
    review.hidden = false;
    review.focus();
  });

  function edit(clear) {
    if (clear) form.reset();
    form.classList.remove("reviewing");
    review.hidden = true;
    list.replaceChildren();
    fields[0].focus();
  }
  form.querySelector("[data-edit]").addEventListener("click", () => edit(false));
  form.querySelector("[data-clear]").addEventListener("click", () => edit(true));
}

function startReveals() {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  if (reduced.matches || !("IntersectionObserver" in window)) return;

  // Move the agent portrait and story together, leaving the controls in place.
  const agentStage = document.querySelector(".agent-stage");
  const agentThreshold = .14;
  const cards = ".plan-row > a, .person, .staff-bio, .leader-card";
  const targets = [
    ".split > *", ".benefits .chapter", cards, ".return-link", ".purpose-copy",
    ".featured .chapter h2", ".agent-stage", ".office .chapter", ".quote-layout > h2",
    ".roster > h2", ".profile > div", ".plans", ".more-plans",
    ".contact-layout > *", ".foot-grid > *"
  ];

  function finish(item) {
    observer.unobserve(item);
    item.classList.remove("reveal-pending", "reveal-in");
    item.style.removeProperty("--reveal-delay");
  }

  function isDestination(item) {
    return item.matches(":focus-within") || item.closest(":target") || item.querySelector(":target");
  }

  const observer = new IntersectionObserver(entries => {
    let previousCard;
    let delay = 0;
    for (const {target, isIntersecting, boundingClientRect, intersectionRatio} of entries) {
      if (!isIntersecting) continue;
      // A jump or a fast scroll can land directly on the content. Show it immediately.
      const top = boundingClientRect.top;
      if (top < innerHeight * .5 || isDestination(target)) {
        finish(target);
        continue;
      }
      // Wait until enough of the portrait is on screen to see it slide in.
      if (target === agentStage && intersectionRatio < agentThreshold) continue;
      // Use the observer's row positions so wrapped cards start a fresh sequence.
      if (target.matches(cards)) {
        const sameRow = previousCard && previousCard.item === target.previousElementSibling
          && Math.abs(previousCard.top - top) < 1;
        delay = sameRow ? Math.min(delay + 50, 150) : 0;
        if (delay) target.style.setProperty("--reveal-delay", delay + "ms");
        previousCard = {item: target, top};
      }
      observer.unobserve(target);
      target.classList.replace("reveal-pending", "reveal-in");
    }
  }, { rootMargin: "24px 0px 4px", threshold: agentStage ? [0, agentThreshold] : 0 });

  // Measure first. Never hide something that has already entered the viewport.
  const pending = Array.from(document.querySelectorAll(targets.join(","))).filter(item =>
    item.getBoundingClientRect().top >= innerHeight && !isDestination(item)
  );
  for (const item of pending) {
    item.classList.add("reveal-pending");
    observer.observe(item);
  }

  // A swipe or a name selection takes priority over the entrance.
  if (agentStage && pending.includes(agentStage)) {
    const controls = agentStage.closest(".featured").querySelector(".agent-controls");
    const settle = () => finish(agentStage);
    agentStage.addEventListener("pointerdown", settle, { once: true });
    controls.addEventListener("click", settle, { once: true });
    controls.addEventListener("focusin", settle, { once: true });
  }

  // Tab and Shift+Tab must never land in a transparent or moving group.
  document.addEventListener("focusin", event => {
    const item = event.target.closest(".reveal-pending, .reveal-in");
    if (item) finish(item);
  });
  document.addEventListener("animationend", event => {
    if (event.animationName === "reveal") finish(event.target);
  });
  reduced.addEventListener("change", () => {
    observer.disconnect();
    for (const item of pending) finish(item);
  }, { once: true });
}
startReveals();
