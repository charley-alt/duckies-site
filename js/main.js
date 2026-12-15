// Duckies — mobile menu, sticky header shadow, footer year
(function () {
  var toggle = document.querySelector('.menu-toggle');
  var nav = document.getElementById('site-nav');
  var header = document.querySelector('.site-header');

  function closeMenu() {
    nav.classList.remove('is-open');
    toggle.setAttribute('aria-expanded', 'false');
  }

  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) closeMenu();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('is-open')) { closeMenu(); toggle.focus(); }
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 960) closeMenu();
    });
  }

  if (header) {
    var onScroll = function () { header.classList.toggle('is-scrolled', window.scrollY > 8); };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  // Top banner: always scrolls gently, as a seamless loop
  var topbar = document.querySelector('.topbar');
  if (topbar) {
    var wrap = topbar.querySelector('.topbar__wrap');
    var track = topbar.querySelector('.topbar__track');
    var originals = Array.prototype.slice.call(track.children);
    var addCopy = function () {
      originals.forEach(function (item) {
        var copy = item.cloneNode(true);
        copy.setAttribute('data-clone', '');
        copy.setAttribute('aria-hidden', 'true');
        copy.querySelectorAll('a').forEach(function (a) { a.tabIndex = -1; });
        track.appendChild(copy);
      });
    };
    var fit = function () {
      track.querySelectorAll('[data-clone]').forEach(function (n) { n.remove(); });
      topbar.classList.add('is-ticker');
      // one "half" must be at least as wide as the screen, then the half is doubled
      var setWidth = track.scrollWidth, copies = 1;
      while (setWidth * copies < wrap.clientWidth) { addCopy(); copies++; }
      var half = Array.prototype.slice.call(track.children);
      half.forEach(function (item) {
        var copy = item.cloneNode(true);
        copy.setAttribute('data-clone', '');
        copy.setAttribute('aria-hidden', 'true');
        copy.querySelectorAll('a').forEach(function (a) { a.tabIndex = -1; });
        track.appendChild(copy);
      });
      track.style.setProperty('--dur', Math.round(track.scrollWidth / 2 / 45) + 's');
    };
    var t;
    window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(fit, 150); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
    fit();
  }

  var year = document.querySelector('[data-year]');
  if (year) year.textContent = new Date().getFullYear();
})();
