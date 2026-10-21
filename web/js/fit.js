// Fit the 1920x1080 TV layout to any screen.
//
// Every lesson screen in data/screens.js is laid out for a 1920x1080 frame (tile font sizes,
// column counts). Android TVs report very different CSS viewports (960x540, 1280x720,
// 1920x1080, 4:3 and ultra-wide panels), so the whole app is drawn in a reference frame whose
// smaller side is 1920x1080 and then scaled uniformly to the real screen. The extra width or
// height on non-16:9 screens is given to the flexible areas (sheet, cards).
//
// Phones in portrait (and very short landscape windows) use the compact layout from app.css
// instead; keep this rule in sync with the "compact" @media query there.

(function (window, document) {
  'use strict';

  var REF_W = 1920;
  var REF_H = 1080;

  function isCompact(w, h) {
    return (h > w && w <= 900) || h < 420;
  }

  function fit() {
    var app = document.getElementById('app');
    if (!app) return;
    var w = window.innerWidth;
    var h = window.innerHeight;

    if (isCompact(w, h)) {
      document.body.classList.add('compact');
      app.style.width = '';
      app.style.height = '';
      app.style.transform = '';
      return;
    }
    document.body.classList.remove('compact');
    var s = Math.min(w / REF_W, h / REF_H);
    app.style.width = (w / s) + 'px';
    app.style.height = (h / s) + 'px';
    app.style.transform = 'scale(' + s + ')';
    window.QAIDA_SCALE = s;
  }

  fit();
  window.addEventListener('resize', fit);
  window.addEventListener('orientationchange', function () { setTimeout(fit, 150); });
  window.qaidaFit = fit;
})(window, document);
