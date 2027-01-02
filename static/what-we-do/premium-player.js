(() => {
  const film = document.getElementById('field-film');
  const player = film.querySelector('video');
  const start = film.querySelector('.ep-video-start');
  const cc = film.querySelector('.ep-cc');
  const captions = player.querySelector('track[kind="captions"]').track;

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
    start.hidden = true;
    syncCaptions();
    cc.hidden = false;
    player.play().catch(() => player.focus({preventScroll: true}));
    player.focus({preventScroll: true});
  }
  start.hidden = false;
  start.addEventListener('click', playField);
  new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting && !player.paused) player.pause();
  }).observe(player);
  player.addEventListener('ended', () => {
    cc.hidden = true;
    start.hidden = false;
  });
})();
