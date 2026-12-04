(function () {
  'use strict';

  const topbar = document.querySelector('header.topbar');
  const nav = topbar && topbar.querySelector('nav.nav-panel');
  if (!topbar || !nav || topbar.querySelector('.mob-nav-bar')) return;

  const homeLink = nav.querySelector('a.nav-panel__link');
  const ctaLink = nav.querySelector('a.nav-panel__cta');
  const homeHref = homeLink ? homeLink.getAttribute('href') : 'index.html';
  const ctaHref = ctaLink ? ctaLink.getAttribute('href') : '#contacts';
  const ctaText = ctaLink ? ctaLink.textContent.trim() : 'ОБСУДИТЬ';

  const bar = document.createElement('div');
  bar.className = 'mob-nav-bar';
  bar.innerHTML =
    '<a class="mob-nav-bar__brand" href="' + homeHref + '" aria-label="ФОКУС — на главную">' +
      '<span class="mob-nav-bar__dot" aria-hidden="true"></span>' +
      '<span>ФОКУС</span>' +
    '</a>' +
    '<div class="mob-nav-bar__right">' +
      '<a class="mob-nav-bar__cta" href="' + ctaHref + '">' + ctaText + '</a>' +
      '<button type="button" class="mob-nav-bar__toggle" aria-label="Открыть меню" aria-expanded="false">' +
        '<svg class="mob-nav-bar__icon-open" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><line x1="4" y1="7" x2="20" y2="7"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="17" x2="20" y2="17"/></svg>' +
        '<svg class="mob-nav-bar__icon-close" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><line x1="6" y1="6" x2="18" y2="18"/><line x1="18" y1="6" x2="6" y2="18"/></svg>' +
      '</button>' +
    '</div>';

  topbar.insertBefore(bar, nav);

  const toggleBtn = bar.querySelector('.mob-nav-bar__toggle');

  function setOpen(open) {
    topbar.classList.toggle('is-mob-open', open);
    toggleBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    toggleBtn.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
  }

  toggleBtn.addEventListener('click', function (e) {
    e.stopPropagation();
    setOpen(!topbar.classList.contains('is-mob-open'));
  });

  nav.addEventListener('click', function (e) {
    if (e.target.closest('a')) setOpen(false);
  });

  document.addEventListener('click', function (e) {
    if (topbar.classList.contains('is-mob-open') && !topbar.contains(e.target)) {
      setOpen(false);
    }
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && topbar.classList.contains('is-mob-open')) {
      setOpen(false);
    }
  });
})();
