(function () {
  'use strict';

  const modal = document.getElementById('vidModal');
  const player = document.getElementById('vidModalPlayer');
  const titleEl = document.getElementById('vidModalTitle');
  const closeBtn = document.getElementById('vidModalClose');

  function openVideo(src, title) {
    if (!modal || !player) return;
    titleEl.textContent = title || 'Видеоролик ФОКУС';
    player.setAttribute('playsinline', '');
    player.setAttribute('webkit-playsinline', '');
    player.src = src;
    player.load();
    modal.classList.add('is-open');
    document.body.style.overflow = 'hidden';
    const playPromise = player.play();
    if (playPromise && typeof playPromise.catch === 'function') {
      playPromise.catch(function () {});
    }
  }

  function closeVideo() {
    if (!modal || !player) return;
    player.pause();
    player.removeAttribute('src');
    player.load();
    modal.classList.remove('is-open');
    document.body.style.overflow = '';
  }

  function launchTour(card, url) {
    const viewport = card && card.querySelector('.tour-card__viewport');
    if (!viewport || !url) return;
    if (!viewport.querySelector('iframe')) {
      viewport.innerHTML =
        '<button type="button" class="tour-fs-close" data-tour-close aria-label="Свернуть 3D-тур">&times; Закрыть</button>' +
        '<iframe src="' + url + '" sandbox="allow-scripts allow-same-origin" allow="xr-spatial-tracking; gyroscope; accelerometer" loading="eager" title="Интерактивный 3D-тур 360"></iframe>' +
        '<a href="../index.html#contacts" class="tour-brand-shield">Заказать 3D-тур в ФОКУС &rarr;</a>';
    }
  }

  function closeAllToursFs() {
    document.querySelectorAll('.tour-card__viewport.is-fullscreen').forEach(function (vp) {
      vp.classList.remove('is-fullscreen');
    });
    document.body.style.overflow = '';
  }

  document.addEventListener('click', function (e) {
    const btn = e.target.closest('[data-video-src]');
    if (btn) {
      e.preventDefault();
      openVideo(
        btn.getAttribute('data-video-src'),
        btn.getAttribute('data-video-title')
      );
      return;
    }

    const closeTourBtn = e.target.closest('[data-tour-close]');
    if (closeTourBtn) {
      e.preventDefault();
      closeAllToursFs();
      return;
    }

    const tourBtn = e.target.closest('[data-tour-url]');
    if (tourBtn) {
      e.preventDefault();
      const card = tourBtn.closest('.tour-card');
      launchTour(card, tourBtn.getAttribute('data-tour-url'));
      return;
    }

    const fsBtn = e.target.closest('[data-tour-fullscreen]');
    if (fsBtn) {
      e.preventDefault();
      const card = fsBtn.closest('.tour-card');
      const url = fsBtn.getAttribute('data-tour-fullscreen');
      launchTour(card, url);
      const viewport = card && card.querySelector('.tour-card__viewport');
      if (viewport) {
        viewport.classList.add('is-fullscreen');
        document.body.style.overflow = 'hidden';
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
    if (e.key === 'Escape') {
      if (modal && modal.classList.contains('is-open')) {
        closeVideo();
      }
      closeAllToursFs();
    }
  });
})();
