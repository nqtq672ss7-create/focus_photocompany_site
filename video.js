(function () {
  'use strict';

  const modal = document.getElementById('vidModal');
  const player = document.getElementById('vidModalPlayer');
  const titleEl = document.getElementById('vidModalTitle');
  const extLink = document.getElementById('vidModalExt');
  const closeBtn = document.getElementById('vidModalClose');

  function openVideo(src, title, fallbackUrl) {
    if (!modal || !player) return;
    titleEl.textContent = title || 'Видеоролик ФОКУС';
    if (extLink) {
      if (fallbackUrl) {
        extLink.href = fallbackUrl;
        extLink.style.display = 'inline';
      } else {
        extLink.style.display = 'none';
      }
    }
    player.src = src;
    player.load();
    modal.classList.add('is-open');
    document.body.style.overflow = 'hidden';
    player.play().catch(function () {});
  }

  function closeVideo() {
    if (!modal || !player) return;
    player.pause();
    player.removeAttribute('src');
    player.load();
    modal.classList.remove('is-open');
    document.body.style.overflow = '';
  }

  document.addEventListener('click', function (e) {
    const btn = e.target.closest('[data-video-src]');
    if (btn) {
      e.preventDefault();
      openVideo(
        btn.getAttribute('data-video-src'),
        btn.getAttribute('data-video-title'),
        btn.getAttribute('data-video-fallback')
      );
      return;
    }

    const tourBtn = e.target.closest('[data-tour-url]');
    if (tourBtn) {
      e.preventDefault();
      const url = tourBtn.getAttribute('data-tour-url');
      const card = tourBtn.closest('.tour-card');
      const viewport = card && card.querySelector('.tour-card__viewport');
      if (viewport && url) {
        viewport.innerHTML =
          '<iframe src="' + url + '" allow="fullscreen; xr-spatial-tracking; gyroscope; accelerometer" allowfullscreen loading="eager" title="Интерактивный 3D-тур 360"></iframe>';
      }
    }
  });

  if (closeBtn) closeBtn.addEventListener('click', closeVideo);
  if (modal) {
    modal.addEventListener('click', function (e) {
      if (e.target === modal) closeVideo();
    });
  }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && modal && modal.classList.contains('is-open')) {
      closeVideo();
    }
  });
})();
