// TV Remote D-pad Spatial Navigation & Touch Support

(function(window) {
  'use strict';

  var currentFocused = null;
  var onBackHandler = null;
  var onPlayPauseHandler = null;

  function getFocusableElements() {
    // Only search in active screen or active modal
    var activeScreen = document.querySelector('.screen.active') || document.body;
    var elements = activeScreen.querySelectorAll(
      '.btn:not([disabled]):not(.hidden), .card:not([disabled]):not(.hidden), .tile:not([disabled]):not(.hidden), .line:not([disabled]):not(.hidden), [tabindex="0"]'
    );
    var visible = [];
    for (var i = 0; i < elements.length; i++) {
      var el = elements[i];
      var rect = el.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0 && window.getComputedStyle(el).display !== 'none' && window.getComputedStyle(el).visibility !== 'hidden') {
        visible.push(el);
      }
    }
    return visible;
  }

  function getCenter(rect) {
    return {
      x: rect.left + rect.width / 2,
      y: rect.top + rect.height / 2
    };
  }

  function setFocus(el, shouldScroll) {
    if (!el) return;
    if (currentFocused && currentFocused !== el) {
      currentFocused.classList.remove('focus');
      if (typeof currentFocused.blur === 'function') {
        currentFocused.blur();
      }
    }
    currentFocused = el;
    el.classList.add('focus');
    if (typeof el.focus === 'function') {
      try {
        el.focus({ preventScroll: true });
      } catch (e) {
        el.focus();
      }
    }
    if (shouldScroll !== false) {
      try {
        el.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'nearest' });
      } catch (e) {}
    }
  }

  function moveFocus(direction) {
    var list = getFocusableElements();
    if (!list.length) return;

    if (!currentFocused || !document.contains(currentFocused) || list.indexOf(currentFocused) === -1) {
      setFocus(list[0]);
      return;
    }

    var curRect = currentFocused.getBoundingClientRect();
    var curCenter = getCenter(curRect);

    var bestCandidate = null;
    var bestScore = Infinity;

    for (var i = 0; i < list.length; i++) {
      var cand = list[i];
      if (cand === currentFocused) continue;

      var candRect = cand.getBoundingClientRect();
      var candCenter = getCenter(candRect);

      var dx = candCenter.x - curCenter.x;
      var dy = candCenter.y - curCenter.y;

      var isValidDir = false;
      var primaryDist = 0;
      var secondaryDist = 0;

      switch (direction) {
        case 'right':
          if (dx > 4) {
            isValidDir = true;
            primaryDist = dx;
            secondaryDist = Math.abs(dy);
          }
          break;
        case 'left':
          if (dx < -4) {
            isValidDir = true;
            primaryDist = -dx;
            secondaryDist = Math.abs(dy);
          }
          break;
        case 'down':
          if (dy > 4) {
            isValidDir = true;
            primaryDist = dy;
            secondaryDist = Math.abs(dx);
          }
          break;
        case 'up':
          if (dy < -4) {
            isValidDir = true;
            primaryDist = -dy;
            secondaryDist = Math.abs(dx);
          }
          break;
      }

      if (isValidDir) {
        // Spatial distance scoring: penalize orthogonal distance heavily
        var score = primaryDist + secondaryDist * 2.5;

        // Give bonus to elements that share row or column
        if (direction === 'left' || direction === 'right') {
          if (Math.abs(dy) < curRect.height * 0.5) score -= 30;
        } else {
          if (Math.abs(dx) < curRect.width * 0.5) score -= 30;
        }

        if (score < bestScore) {
          bestScore = score;
          bestCandidate = cand;
        }
      }
    }

    if (bestCandidate) {
      setFocus(bestCandidate, true);
    }
  }

  // Handle keydown events
  window.addEventListener('keydown', function(e) {
    var key = e.key || '';
    var code = e.keyCode || 0;

    // Arrow navigation
    if (key === 'ArrowRight' || code === 39) {
      e.preventDefault();
      moveFocus('right');
    } else if (key === 'ArrowLeft' || code === 37) {
      e.preventDefault();
      moveFocus('left');
    } else if (key === 'ArrowDown' || code === 40) {
      e.preventDefault();
      moveFocus('down');
    } else if (key === 'ArrowUp' || code === 38) {
      e.preventDefault();
      moveFocus('up');
    } else if (key === 'Enter' || code === 13 || key === 'Select' || code === 66) {
      // Activate focused element
      if (currentFocused && typeof currentFocused.click === 'function') {
        e.preventDefault();
        currentFocused.click();
      }
    } else if (key === 'Escape' || code === 27 || key === 'Backspace' || code === 8 || code === 4) {
      // Back button
      if (typeof onBackHandler === 'function') {
        var handled = onBackHandler();
        if (handled) {
          e.preventDefault();
        }
      }
    } else if (key === 'MediaPlayPause' || key === 'MediaPlay' || key === 'MediaPause' || code === 179) {
      if (typeof onPlayPauseHandler === 'function') {
        e.preventDefault();
        onPlayPauseHandler();
      }
    }
  }, { capture: true });

  // Update focus on mouse hover / touch
  document.addEventListener('pointerdown', function(e) {
    var target = e.target;
    while (target && target !== document.body) {
      if (target.matches && target.matches('.btn, .card, .tile, .line, [tabindex="0"]')) {
        setFocus(target, false);
        break;
      }
      target = target.parentElement;
    }
  });

  // Global back handler called by Android MainActivity via evaluateJavascript
  window.qaidaBack = function() {
    if (typeof onBackHandler === 'function') {
      return onBackHandler();
    }
    return false;
  };

  window.QaidaNav = {
    setFocus: setFocus,
    getFocused: function() { return currentFocused; },
    moveFocus: moveFocus,
    onBack: function(fn) { onBackHandler = fn; },
    onPlayPause: function(fn) { onPlayPauseHandler = fn; },
    resetFocus: function(container) {
      var scope = container || document.querySelector('.screen.active') || document.body;
      var first = scope.querySelector('.btn.go, .card, .tile, .btn, [tabindex="0"]');
      if (first) {
        setFocus(first);
      }
    }
  };

})(window);
