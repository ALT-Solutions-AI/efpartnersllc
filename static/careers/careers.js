(() => {
  const one = selector => document.querySelector(selector);
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const mobile = matchMedia('(max-width: 900px)');
  const player = one('.ep-video video');
  const start = one('.ep-video-start');
  const cc = one('.ep-cc');
  const captions = player.querySelector('track[kind="captions"]').track;
  const stopOthers = new EventTarget();

  function syncCaptions() {
    const enabled = captions.mode === 'showing';
    cc.setAttribute('aria-pressed', String(enabled));
    cc.title = enabled ? 'Turn captions off' : 'Turn captions on';
  }
  player.textTracks.addEventListener('change', syncCaptions);
  cc.addEventListener('click', () => {
    captions.mode = captions.mode === 'showing' ? 'disabled' : 'showing';
  });

  function playField() {
    stopOthers.dispatchEvent(new Event('pause'));
    start.hidden = true;
    syncCaptions();
    cc.hidden = false;
    player.play().catch(() => player.focus({preventScroll: true}));
    player.focus({preventScroll: true});
  }
  start.hidden = false;
  start.addEventListener('click', playField);
  one('[data-watch]').addEventListener('click', playField);
  player.addEventListener('play', () => stopOthers.dispatchEvent(new Event('pause')));
  new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting && !player.paused) player.pause();
  }).observe(player);
  player.addEventListener('ended', () => {
    cc.hidden = true;
    start.hidden = false;
  });

  // Play through stills and chapter text while the two original films are pending.
  document.querySelectorAll('[data-reel]').forEach(box => {
    const frames = [...box.querySelectorAll('.ep-chapter')];
    const picks = [...box.querySelectorAll('[data-pick]')];
    const play = box.querySelector('.ep-play');
    const line = box.querySelector('.ep-progress');
    const status = box.querySelector('.ep-nav span');
    const length = picks.length ? 10500 : 4200;
    const label = play.getAttribute('aria-label').slice(5);
    let index = 0, elapsed = 0, last = 0, frame = 0;
    function setButton(verb) {
      play.querySelector('span').textContent = verb + ' preview';
      play.setAttribute('aria-label', verb + ' ' + label);
      box.classList.toggle('ep-running', verb === 'Pause');
    }
    function pause() {
      if (!frame) return;
      cancelAnimationFrame(frame);
      frame = 0;
      setButton('Resume');
    }
    function show(i, active) {
      index = (i + frames.length) % frames.length;
      elapsed = 0;
      line.style.transform = 'scaleX(0)';
      frames.forEach((part, n) => {
        part.hidden = index !== n;
        part.querySelectorAll('.ep-cover').forEach(item => item.hidden = active);
        part.querySelectorAll('.ep-still').forEach(item => item.hidden = !active);
      });
      box.classList.toggle('ep-revealed', active);
      picks.forEach((pick, n) => pick.setAttribute('aria-pressed', String(n === index)));
      if (status) status.textContent = 'Photo previews · ' + (index+1) + ' of ' + frames.length;
    }
    function advance(now) {
      elapsed += now - last;
      last = now;
      line.style.transform = 'scaleX(' + Math.min(elapsed / length, 1) + ')';
      if (elapsed >= length) {
        if (index + 1 === frames.length) {
          pause();
          show(0, false);
          setButton('Play');
          return;
        }
        show(index + 1, true);
      }
      frame = requestAnimationFrame(advance);
    }
    function choose(i) {
      pause();
      show(i, false);
      setButton('Play');
    }
    play.addEventListener('click', () => {
      if (frame) return pause();
      player.pause();
      stopOthers.dispatchEvent(new Event('pause'));
      if (!box.classList.contains('ep-revealed')) show(index, true);
      last = performance.now();
      frame = requestAnimationFrame(advance);
      setButton('Pause');
    });
    picks.forEach((item, i) => {
      item.addEventListener('click', () => choose(i));
      item.addEventListener('keydown', event => {
        if (!['ArrowLeft','ArrowRight'].includes(event.key)) return;
        event.preventDefault();
        choose(i + (event.key === 'ArrowRight' ? 1 : -1));
        picks[index].focus();
      });
    });
    box.querySelector('[data-next]').addEventListener('click', () => choose(index+1));
    stopOthers.addEventListener('pause', pause);
    document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
    new IntersectionObserver(([entry]) => { if (!entry.isIntersecting) pause(); }).observe(play.closest('.ep-screen'));
    show(0, false);
  });

  const panels = [...document.querySelectorAll('.ep-panel')];
  function openPanel(i) {
    panels.forEach((panel, n) => {
      panel.classList.toggle('expanded', n === i);
      panel.querySelector('button').setAttribute('aria-expanded', String(i === n));
      panel.querySelector('.ep-detail').setAttribute('aria-hidden', String(n !== i));
    });
  }
  panels.forEach((panel, i) => {
    const tab = panel.querySelector('button');
    panel.addEventListener('pointerenter', e => {
      if (e.pointerType === 'mouse' && !mobile.matches) openPanel(i);
    });
    tab.addEventListener('click', () => {
      const from = tab.getBoundingClientRect().top;
      openPanel(mobile.matches && panel.classList.contains('expanded') ? -1 : i);
      if (mobile.matches && tab.getBoundingClientRect().top < one('.masthead').offsetHeight && from > 0)
        tab.scrollIntoView({block:'start'});
    });
    tab.addEventListener('keydown', e => {
      const shift = {ArrowRight:1, ArrowLeft:-1, ArrowUp:-1, ArrowDown:1}[e.key];
      if (!shift) return;
      e.preventDefault();
      const next = (i + shift + panels.length) % panels.length;
      openPanel(next);
      panels[next].querySelector('button').focus();
    });
  });
  openPanel(0);
  const drawings = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        entry.target.classList.add('ep-in-view');
        drawings.unobserve(entry.target);
      }
    }
  }, {threshold:.28});
  drawings.observe(one('.ep-panels'));
  mobile.addEventListener('change', () => {
    if (!one('.ep-panel.expanded')) openPanel(0);
  });

  const awards = one('.ep-awards');
  const culture = one('.ep-culture');
  const record = one('.ep-record');
  const historyCard = one('.ep-card');
  const historyBox = one('.ep-depth');
  function count() {
    const amounts = [...record.querySelectorAll('[data-number]')].map(el => [el.firstElementChild, +el.dataset.number]);
    const begin = performance.now();
    function draw(t) {
      const progress = reduced.matches ? 1 : Math.min(1, Math.max(0, (t-begin)/1660));
      for (const [text, end] of amounts) text.textContent = Math.round(end * (1 - (1-progress)**3)).toLocaleString('en-US');
      if (progress < 1) requestAnimationFrame(draw);
    }
    draw(begin);
  }
  if (culture.getBoundingClientRect().top > innerHeight) culture.classList.add('waiting');
  const reveal = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      reveal.unobserve(entry.target);
      if (entry.target === culture) culture.classList.remove('waiting');
      if (entry.target === record) count();
    }
  }, {threshold:.15});
  reveal.observe(culture);
  reveal.observe(record);

  // Give the portrait and text distinct depths. On touch screens the tilt
  // follows scroll progress without intercepting the native scrolling gesture.
  const leftPhoto = awards.querySelector('.ep-wing');
  let pointer = null, id = 0;
  const clamp = n => Math.min(1, Math.max(-1, n));

  function update() {
    id = 0;
    if (reduced.matches) return;
    const rect = historyBox.getBoundingClientRect();
    const photo = leftPhoto.getBoundingClientRect();

    if (rect.bottom > 0 && rect.top < innerHeight) {
      const u = pointer && (pointer.x - rect.left) / rect.width;
      const v = pointer && (pointer.y - rect.top) / rect.height;
      const over = pointer && u>=0 && u<=1 && v>=0 && v<=1;
      const travel = clamp((rect.top + (rect.height - innerHeight)/2) / ((innerHeight + rect.height)*.43));
      const x = over ? 2*u-1 : 0;
      const y = over ? 2*v-1 : travel;
      historyBox.classList.toggle('tracking', Boolean(over));
      const style = historyCard.style;
      style.setProperty('--rx', (over ? -6*y : 9*travel)+'deg');
      style.setProperty('--ry', (over ? 8*x : -4*travel)+'deg');
      style.setProperty('--px', (over ? 8*x : -5*travel)+'px');
      style.setProperty('--py', (over ? 6*y : -10*travel)+'px');
      style.setProperty('--light-x', (50+50*x)+'%');
      style.setProperty('--light-y', (50+50*y)+'%');
      style.setProperty('--shade-x', (-15*x)+'px');
    }

    // Prepare both photos just before they enter, using the same pixel offset.
    if (photo.bottom >= -64 && photo.top <= innerHeight + 64) {
      const center = (innerHeight - photo.height) / 2;
      const distance = center - photo.top;
      // Use the space below the viewport for a longer glide on entry.
      // Once visible, stay inside the crop and return to zero at the midpoint.
      const remaining = Math.max(0, Math.min(photo.top, photo.bottom - innerHeight));
      const approach = remaining * remaining / (remaining + photo.height * .1);
      const drift = photo.height * .033 * Math.tanh(distance / (photo.height * .22));
      awards.style.setProperty('--float', (drift - approach * .14).toFixed(2)+'px');
    }
  }
  const schedule = () => { if (!id) id = requestAnimationFrame(update); };
  historyBox.addEventListener('pointermove', e => {
    if (e.pointerType === 'touch') return;
    pointer = {x:e.clientX, y:e.clientY};
    schedule();
  });
  function resetPointer() {
    pointer = null;
    schedule();
  }
  historyBox.addEventListener('pointerleave', resetPointer);
  historyBox.addEventListener('pointercancel', resetPointer);
  addEventListener('scroll', schedule, {passive:true});
  addEventListener('resize', resetPointer);
  reduced.addEventListener('change', resetPointer);
  update();
})();
