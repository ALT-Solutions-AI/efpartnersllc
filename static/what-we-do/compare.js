(() => {
  const panels = [...document.querySelectorAll('.plan-panels .plan-detail')];
  const wide = matchMedia('(min-width: 1001px)');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');

  // Keep native disclosure behavior on small screens and preserve direct plan links.
  function syncLayout() {
    if (wide.matches && !panels.some(panel => panel.open)) panels[0].open = true;
  }
  wide.addEventListener('change', syncLayout);
  syncLayout();
  panels.forEach((panel, index) => {
    const summary = panel.querySelector('summary');
    // Scrolling a plan under a stationary cursor shouldn't select it.
    summary.addEventListener('pointermove', event => {
      if (!panel.open && wide.matches && event.pointerType === 'mouse' && !panel.parentElement.querySelector('.plan-content:focus-within')) {
        panel.open = true;
      }
    });
    summary.addEventListener('click', event => {
      if (wide.matches && panel.open) event.preventDefault();
      if (wide.matches || panel.open) return;
      // Closing a taller plan above can pull the tapped heading behind the masthead.
      requestAnimationFrame(() => {
        if (panel.open && summary.getBoundingClientRect().top < document.querySelector('.masthead').offsetHeight) {
          summary.scrollIntoView({block:'start', behavior:'instant'});
        }
      });
    });
    summary.addEventListener('keydown', event => {
      const step = {ArrowLeft:-1, ArrowRight:1, ArrowUp:-1, ArrowDown:1}[event.key];
      if (!step) return;
      event.preventDefault();
      const next = panels[(index + step + panels.length) % panels.length];
      if (wide.matches) next.open = true;
      next.querySelector('summary').focus();
    });
  });

  if (reduced.matches || !('IntersectionObserver' in window)) return;
  const artwork = document.querySelectorAll('#plans .plan-icon, #questions .coverage-mark');
  if (!artwork.length) return;
  const observer = new IntersectionObserver(entries => {
    let offset = 0;
    for (const {target, intersectionRatio} of entries) {
      if (intersectionRatio < .3) continue;
      observer.unobserve(target);
      target.style.setProperty('--start', offset + 'ms');
      target.classList.replace('draw-ready', 'drawing');
      offset += 85;
    }
  }, {threshold: .3});
  for (const svg of artwork) {
    // Normalize path lengths without changing the original icon geometry.
    for (const shape of svg.querySelectorAll('path, rect')) shape.setAttribute('pathLength', '1');
    svg.classList.add('draw-ready');
    observer.observe(svg);
  }
  for (const panel of panels) {
    const icon = panel.querySelector('.plan-icon');
    panel.addEventListener('toggle', () => {
      if (!panel.open || !icon.classList.contains('drawing')) return;
      // Restart the same keyframes without the entrance stagger.
      icon.classList.remove('drawing');
      icon.style.setProperty('--start', '0ms');
      void getComputedStyle(icon.firstElementChild).animationName;
      icon.classList.add('drawing');
    });
  }
  reduced.addEventListener('change', () => {
    observer.disconnect();
    for (const svg of artwork) svg.classList.remove('draw-ready', 'drawing');
  }, {once:true});
})();
