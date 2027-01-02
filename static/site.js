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
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const compact = matchMedia(video.previousElementSibling.querySelector("source").media);
  const saveData = navigator.connection?.saveData;
  if (!video.canPlayType("video/mp4")) return;
  let blocked = false;
  let visible = false;

  function sync() {
    if (!visible || motion.matches || saveData || blocked || document.hidden) {
      video.pause();
      return;
    }
    if (!video.src) {
      video.muted = true;
      video.src = compact.matches ? video.dataset.small : video.dataset.wide;
    }
    video.play().catch(error => {
      if (error.name !== "AbortError") blocked = true;
    });
  }

  video.addEventListener("playing", () => {
    video.classList.add("ready");
  });
  video.addEventListener("error", () => {
    blocked = true;
    video.classList.remove("ready");
  });
  motion.addEventListener("change", sync);
  compact.addEventListener("change", () => {
    if (!video.src) return;
    video.classList.remove("ready");
    video.removeAttribute("src");
    video.load();
    sync();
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

function startCarousel(section) {
  const stage = section.querySelector("[data-stage], .quote-stage");
  const panels = Array.from(stage.querySelectorAll("[data-panel]"));
  if (panels.length < 2) return;
  const controls = Array.from(section.querySelectorAll("[data-show]"));
  const steps = section.querySelector(".step-buttons");
  const multi = stage.matches(".preview-strip");
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const interval = section.hasAttribute("data-cycle") ? Number(section.dataset.cycle) || 8000 : 0;
  let index = 0, count = 0, visible = false;
  const progress = section.querySelector(".gallery-progress input");
  const current = section.querySelector("[data-current]");
  const rotation = section.querySelector("[data-rotation]");
  let paused = false;
  let timer, gesture, swipedAt = -Infinity;
  stage.classList.add("switching");
  section.style.setProperty("--duration", interval + "ms");

  function schedule() {
    clearTimeout(timer);
    const playing = Boolean(interval && visible && !motion.matches && !document.hidden &&
      !paused && !gesture && count < panels.length && !stage.contains(document.activeElement));
    section.classList.toggle("playing", playing);
    stage.setAttribute("aria-live", playing ? "off" : "polite");
    if (playing) timer = setTimeout(() => show(index + 1), interval);
  }

  function show(next) {
    if (progress) stage.classList.toggle("sliding", Math.abs(next - index) === 1);
    index = (next + panels.length) % panels.length;
    panels.forEach((panel, i) => {
      const offset = (i - index + panels.length) % panels.length;
      if (progress) {
        // Keep one extra slide beyond each edge so a drag never uncovers a gap.
        const slot = offset > panels.length / 2 ? offset - panels.length : offset;
        panel.hidden = Math.abs(slot) > 2;
        if (!panel.hidden) panel.querySelector("img").loading = "eager";
        panel.style.setProperty("--slot", slot);
        panel.setAttribute("aria-hidden", String(slot !== 0));
        return;
      }
      panel.hidden = offset >= count;
      if (panel.hidden) panel.querySelector("video")?.pause();
    });
    // DOM order follows the visible portraits, including when the list wraps.
    if (multi) {
      const shown = Array.from(stage.querySelectorAll("[data-panel]:not([hidden])"));
      if (shown.some((item,i) => item !== panels[(index + i) % panels.length])) {
        for (let i = 0; i < count; i++) stage.append(panels[(index + i) % panels.length]);
      }
    }
    controls.forEach((button, i) => button.setAttribute("aria-pressed", String(index === i)));
    if (progress) {
      current.textContent = String(index + 1).padStart(2, "0");
      progress.value = index + 1;
      progress.style.setProperty("--progress", (100 * index / (panels.length - 1)) + "%");
      progress.setAttribute("aria-valuetext", (index + 1) + " of " + panels.length + ". " + panels[index].querySelector("img").alt);
    }
    schedule();
  }

  function pause(value) {
    paused = value;
    rotation.classList.toggle("paused", paused);
    rotation.setAttribute("aria-label", paused ? "Resume slideshow" : "Pause slideshow");
    schedule();
  }

  if (rotation) {
    const expand = section.querySelector("[data-expand]");
    const dialog = section.querySelector(".full-photo");
    rotation.hidden = motion.matches;
    motion.addEventListener("change", () => { rotation.hidden = motion.matches; });
    rotation.addEventListener("click", () => pause(!paused));
    section.addEventListener("focusin", event => {
      if (event.target.closest("[data-step],[data-expand],.gallery-progress")) pause(true);
    });
    progress.addEventListener("input", () => {
      pause(true);
      show(progress.valueAsNumber - 1);
    });
    stage.addEventListener("click", event => {
      if (event.defaultPrevented) return;
      const panel = event.target.closest("[data-panel]");
      if (!panel) return;
      const slot = Number(panel.style.getPropertyValue("--slot"));
      if (!slot) expand.click();
      else {
        pause(true);
        show(index + Math.sign(slot));
      }
    });
    expand.hidden = false;
    expand.addEventListener("click", () => {
      pause(true);
      const img = panels[index].querySelector("img").cloneNode();
      img.loading = "eager";
      dialog.querySelector("img")?.remove();
      dialog.append(img);
      // The native dialog will return focus here, even after a tap on the photo.
      expand.focus({preventScroll:true});
      dialog.showModal();
    });
  }

  function size() {
    const next = Math.min(panels.length, Number(getComputedStyle(stage).getPropertyValue("--count")) || 1);
    if (next === count) return;
    count = next;
    if (steps) steps.hidden = count === panels.length;
    const active = panels.indexOf(document.activeElement);
    show(active < 0 ? index : active);
  }
  size();
  if (multi && "ResizeObserver" in window) new ResizeObserver(size).observe(stage);
  for (const button of section.querySelectorAll("[data-step]")) {
    button.addEventListener("click", () => {
      if (rotation) pause(true);
      show(index + Number(button.dataset.step));
    });
  }
  controls.forEach((button, i) => button.addEventListener("click", () => show(i)));
  stage.addEventListener("focusin", schedule);
  stage.addEventListener("focusout", () => requestAnimationFrame(schedule));
  section.addEventListener("keydown", event => {
    if (event.altKey || event.metaKey || event.ctrlKey || !event.target.closest("[data-step],[data-show],.preview-person,.gallery-tools button")) return;
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    event.preventDefault();
    if (rotation) pause(true);
    const fromPanel = stage.contains(event.target);
    show(index + (event.key === "ArrowRight" ? 1 : -1));
    if (fromPanel) panels[index].focus({preventScroll:true});
    if (controls.length) controls[index].focus({preventScroll:true});
  });

  // Preserve vertical scrolling and taps while tracking horizontal drags.
  if (interval) {
    stage.addEventListener("pointerdown", event => {
      if (!event.isPrimary || event.button !== 0 || count === panels.length) return;
      gesture = {id:event.pointerId, x:event.clientX, y:event.clientY};
      event.target.setPointerCapture(event.pointerId);
      schedule();
    });
    stage.addEventListener("dragstart", event => event.preventDefault());
    if (progress) stage.addEventListener("pointermove", event => {
      if (event.pointerId !== gesture?.id || motion.matches) return;
      const dx = event.clientX - gesture.x;
      if (!gesture.dragging && Math.abs(dx) < Math.max(6, Math.abs(event.clientY - gesture.y))) return;
      if (!gesture.dragging) {
        gesture.dragging = true;
        gesture.stride = panels[index].offsetWidth * .82;
        stage.classList.add("sliding", "dragging");
      }
      stage.style.setProperty("--drag", Math.max(-1, Math.min(1, dx / gesture.stride)));
    });
    function endGesture(event) {
      if (event.pointerId !== gesture?.id) return;
      const dx = event.clientX - gesture.x;
      const swipe = event.type === "pointerup" && Math.abs(dx) > Math.max(38, Math.abs(event.clientY - gesture.y) * 1.25);
      if (swipe || gesture.dragging) swipedAt = performance.now();
      if (progress) {
        stage.classList.remove("dragging");
        stage.style.removeProperty("--drag");
        if (swipe || gesture.dragging) pause(true);
      }
      gesture = null;
      if (swipe) show(index + (dx < 0 ? 1 : -1));
      else schedule();
    }
    stage.addEventListener("pointerup", endGesture);
    stage.addEventListener("pointercancel", endGesture);
    stage.addEventListener("click", event => {
      if (event.detail && performance.now() - swipedAt < 350) event.preventDefault();
    }, true);
    if ("IntersectionObserver" in window) {
      const observer = new IntersectionObserver(([entry]) => {
        visible = entry.intersectionRatio >= .35;
        schedule();
      }, {threshold:.35});
      observer.observe(stage);
    }
    motion.addEventListener("change", schedule);
    document.addEventListener("visibilitychange", schedule);
    window.addEventListener("pagehide", () => clearTimeout(timer));
    window.addEventListener("pageshow", schedule);
  }
}

document.querySelectorAll("[data-switcher]").forEach(startCarousel);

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

// Still previews open a written overview while the film and captions are pending.
for (const trigger of document.querySelectorAll(".preview-open,[data-film]")) {
  const panel = document.getElementById(trigger.dataset.film || trigger.getAttribute("aria-controls"));
  if (!panel?.showModal) continue;
  trigger.hidden = false;
  trigger.addEventListener("click", event => {
    event.preventDefault();
    panel.showModal();
    if (trigger.dataset.film) panel.querySelector("video").play().catch(() => {});
  });
  panel.addEventListener("close", () => panel.querySelector("video")?.pause());
}

// The outline has a longer timeline than the card reveal. Trace it once,
// even when the visitor jumps straight to the plans from the hero.
function tracePlanFrames() {
  const frames = [...document.querySelectorAll(".plan-frame")];
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  if (!frames.length || motion.matches || !("IntersectionObserver" in window)) return;
  const observer = new IntersectionObserver(entries => {
    for (const {target, isIntersecting} of entries) {
      if (!isIntersecting) continue;
      observer.unobserve(target);
      target.classList.replace("waiting", "tracing");
      target.addEventListener("animationend", () => target.classList.remove("tracing"), {once:true});
    }
  }, {threshold:.25});
  for (const frame of frames) {
    if (frame.getBoundingClientRect().top < innerHeight) continue;
    frame.classList.add("waiting");
    observer.observe(frame);
  }
  motion.addEventListener("change", () => {
    observer.disconnect();
    for (const frame of frames) frame.classList.remove("waiting","tracing");
  }, {once:true});
}
tracePlanFrames();

// Measure the balanced paragraph at its current width, then restore the original
// text node after the entrance so it can reflow freely at any zoom or width.
async function revealBannerLines(block) {
  const text = block.firstChild;
  const range = document.createRange();
  const starts = [];
  let lastTop;
  for (const word of text.data.matchAll(/\S+/g)) {
    range.setStart(text, word.index);
    range.setEnd(text, word.index + 1);
    const top = range.getBoundingClientRect().top;
    if (top !== lastTop) starts.push(word.index);
    lastTop = top;
  }
  const lines = starts.map((start, i) => {
    const line = document.createElement("span");
    line.className = "opening-line";
    line.textContent = text.data.slice(start, starts[i + 1]);
    line.style.setProperty("--line-delay", i * 65 + "ms");
    return line;
  });
  const restore = () => block.replaceChildren(text);
  block.replaceChildren(...lines);
  window.addEventListener("resize", restore, {once: true});
  await Promise.allSettled(block.getAnimations({subtree: true}).map(a => a.finished));
  window.removeEventListener("resize", restore);
  restore();
}

function startReveals() {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  if (reduced.matches || !("IntersectionObserver" in window)) return;

  // Move the agent portrait and story together, leaving the controls in place.
  const agentStage = document.querySelector(".agent-stage");
  const agentThreshold = .14;
  const band = document.querySelector(".agency-band");
  const bandThreshold = .45;
  const openingTime = performance.now();
  const premiumFeature = document.querySelector(".premium-feature");
  const filmThreshold = .12;
  const thresholds = [0];
  if (agentStage) thresholds.push(agentThreshold);
  if (band) thresholds.push(bandThreshold);
  if (premiumFeature) thresholds.push(filmThreshold);
  const cards = ".plan-row > a, .person, .directory li, .leader-card";
  const targets = [
    ".split > *", ".benefits .chapter", cards, ".plan-lead", ".purpose-copy",
    ".featured .chapter h2", ".agent-stage", ".office .chapter", ".quote-layout > h2",
    ".roster > h2", ".profile > div", ".plans", ".more-plans",
    ".contact-layout > *", ".foot-grid > *", ".agency-band > *"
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
      if (isDestination(target) || (top < innerHeight * .5 && target !== premiumFeature && target.parentElement !== band)) {
        finish(target);
        continue;
      }
      // Wait until enough of the portrait is on screen to see it slide in.
      if (target === agentStage && intersectionRatio < agentThreshold) continue;
      if (target.parentElement === band) {
        if (intersectionRatio < bandThreshold && top > 0) continue;
        // Start after the hero on landing, or immediately on a later scroll.
        const start = Math.max(0, 590 - (performance.now() - openingTime));
        if (target.matches("p") && target.getAnimations && target.childNodes.length === 1 &&
            target.firstChild?.nodeType === Node.TEXT_NODE) {
          // Measure just before the first line moves, after the preloaded font settles.
          observer.unobserve(target);
          setTimeout(() => {
            if (!target.classList.contains("reveal-pending")) return;
            finish(target);
            revealBannerLines(target);
          }, start + 130);
          continue;
        }
        target.style.setProperty("--reveal-delay", start + "ms");
      }
      if (target === premiumFeature && intersectionRatio < filmThreshold && top > 0) continue;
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
  }, { rootMargin: "24px 0px 4px", threshold: thresholds });

  // The featured film and homepage banner also enter on first load.
  const pending = Array.from(document.querySelectorAll(targets.join(","))).filter(item =>
    (item === premiumFeature || item.parentElement === band || item.getBoundingClientRect().top >= innerHeight) && !isDestination(item)
  );
  for (const item of pending) {
    item.classList.add("reveal-pending");
    observer.observe(item);
  }

  // A swipe or a name selection takes priority over the entrance.
  if (agentStage && pending.includes(agentStage)) {
    const controls = agentStage.closest(".featured").querySelector(".agent-controls, .team-navigation");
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
