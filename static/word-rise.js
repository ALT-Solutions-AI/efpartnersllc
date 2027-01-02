(() => {
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  if (motion.matches || !window.IntersectionObserver || !Element.prototype.getAnimations) return;

  // Keep inline links in place. Only their text is wrapped, and only during the reveal.
  function rise(block) {
    block.classList.remove('rise-ready');
    if (motion.matches || block.closest('summary:focus') || block.matches(':focus-within')) return;
    const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
    const text = [];
    while (walker.nextNode()) {
      if (walker.currentNode.data.trim()) text.push(walker.currentNode);
    }
    const step = block.classList.contains('rise-repeat') ? 12 : block.dataset.rise === 'answer' ? 26 : 55;
    let delay = 0;
    const masks = [];
    for (const node of text) {
      if (block.dataset.rise === 'field' && delay) delay += 300;
      node.replaceWith(...node.data.split(/(\s+)/).map(part => {
        if (!part.trim()) return part;
        const mask = document.createElement('span');
        const word = document.createElement('span');
        mask.className = 'rise-mask';
        word.textContent = part;
        word.style.setProperty('--delay', delay + 'ms');
        mask.append(word);
        masks.push(mask);
        delay += step;
        return mask;
      }));
    }
    const animations = block.getAnimations({subtree: true});
    Promise.allSettled(animations.map(a => a.finished)).then(() => {
      for (const mask of masks) mask.replaceWith(mask.textContent);
      block.normalize();
    });
  }

  const observer = new IntersectionObserver(entries => {
    for (const {target, isIntersecting} of entries) {
      if (!isIntersecting || target.closest('details:not([open]) > p')) continue;
      observer.unobserve(target);
      rise(target);
    }
  }, {threshold: .15});
  for (const block of document.querySelectorAll('[data-rise]')) {
    block.classList.add('rise-ready');
    observer.observe(block);
    if (block.dataset.rise !== 'answer') continue;
    const details = block.closest('details');
    // Re-arm only the answer. Keep the question and keyboard focus steady.
    details.addEventListener('toggle', () => {
      if (details.open || motion.matches) return;
      block.classList.add('rise-ready', 'rise-repeat');
      observer.observe(block);
    });
  }
  motion.addEventListener('change', () => {
    observer.disconnect();
    document.querySelectorAll('.rise-ready').forEach(el => el.classList.remove('rise-ready'));
  }, {once: true});
})();
