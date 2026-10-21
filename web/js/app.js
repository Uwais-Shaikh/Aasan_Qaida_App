// Main Application Controller: Screen routing, Page rendering, and State management

(function(window) {
  'use strict';

  var PASTEL_PALETTE = [
    { bg: 'var(--pink)', text: 'var(--pink-t)' },
    { bg: 'var(--mint)', text: 'var(--mint-t)' },
    { bg: 'var(--sky)', text: 'var(--sky-t)' },
    { bg: 'var(--sun)', text: 'var(--sun-t)' },
    { bg: 'var(--lav)', text: 'var(--lav-t)' },
    { bg: 'var(--leaf)', text: 'var(--leaf-t)' }
  ];

  var HOME_CARDS = [
    { n: 'Sabaq 1', t: 'Mufradaat', ar: 'ا ب', page: 1 },
    { n: 'Sabaq 2', t: 'Murakkabaat', ar: 'لا', page: 4 },
    { n: 'Sabaq 3', t: 'Harakaat', ar: 'بَ بِ', page: 11 },
    { n: 'Sabaq 4', t: 'Huroof-e-madd', ar: 'بَا', page: 18 },
    { n: 'Sabaq 5', t: 'Harakaat-e-madd', ar: 'بٰ', page: 25 },
    { n: 'Sabaq 6', t: 'Huroof-e-leen', ar: 'بَوْ', page: 31 },
    { n: 'Sabaq 7', t: 'Tanween', ar: 'بً', page: 38 },
    { n: 'Sabaq 8', t: 'Jazm', ar: 'اَبْ', page: 44 },
    { n: 'Sabaq 9', t: 'Qalqala', ar: 'قْ', page: 47 },
    { n: 'Sabaq 10', t: 'Tashdeed', ar: 'بّ', page: 48 },
    { n: 'Sabaq 11–15', t: 'Noon / Meem saakin', ar: 'مِنْ', page: 52 },
    { n: 'Sabaq 16–22', t: 'Qawaid', ar: 'ﷲ', page: 62 }
  ];

  var currentPageNumber = 1;
  var currentMode = 'hijje';
  var currentActiveCardEl = null;
  var pagePlayableItems = [];
  var toastTimer = null;

  // Completed pages store in localStorage
  function getCompletedPages() {
    try {
      var raw = localStorage.getItem('qaida_completed_pages');
      return raw ? JSON.parse(raw) : [];
    } catch (e) {
      return [];
    }
  }

  function markPageCompleted(pno) {
    try {
      var list = getCompletedPages();
      if (list.indexOf(pno) === -1) {
        list.push(pno);
        localStorage.setItem('qaida_completed_pages', JSON.stringify(list));
      }
    } catch (e) {}
    renderHomeCards();
  }

  function showToast(msg) {
    var toast = document.getElementById('toast');
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add('show');
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(function() {
      toast.classList.remove('show');
    }, 2500);
  }
  window.showToast = showToast;

  function showScreen(screenId) {
    document.querySelectorAll('.screen').forEach(function(s) {
      s.classList.remove('active');
    });
    var target = document.getElementById(screenId);
    if (target) {
      target.classList.add('active');
      QaidaNav.resetFocus(target);
    }
  }

  /* ============================================================
     RENDER HOME SCREEN
     ============================================================ */
  function renderHomeCards() {
    var container = document.getElementById('homeCards');
    if (!container) return;
    container.innerHTML = '';

    var completed = getCompletedPages();

    for (var i = 0; i < HOME_CARDS.length; i++) {
      var item = HOME_CARDS[i];
      var pal = PASTEL_PALETTE[i % PASTEL_PALETTE.length];
      var isDone = completed.indexOf(item.page) !== -1;

      var card = document.createElement('div');
      card.className = 'card' + (isDone ? ' completed' : '');
      card.style.background = pal.bg;
      card.style.color = pal.text;
      card.setAttribute('tabindex', '0');

      card.innerHTML =
        '<span class="star">&#9733;</span>' +
        '<span class="ar">' + item.ar + '</span>' +
        '<span class="n">' + item.n + '</span>' +
        '<span class="t">' + item.t + '</span>';

      (function(targetPage, cardEl) {
        cardEl.addEventListener('click', function() {
          currentActiveCardEl = cardEl;
          openPage(targetPage);
        });
      })(item.page, card);

      container.appendChild(card);
    }
  }

  /* ============================================================
     RENDER LESSON / PAGE SCREEN
     ============================================================ */
  function getPageData(pno) {
    var pages = (window.QAIDA && window.QAIDA.pages) || [];
    for (var i = 0; i < pages.length; i++) {
      if (pages[i].page === pno) return pages[i];
    }
    // Return first page if not found
    return pages[0] || null;
  }

  function getAvailablePageNumbers() {
    var pages = (window.QAIDA && window.QAIDA.pages) || [];
    return pages.map(function(p) { return p.page; }).sort(function(a,b) { return a - b; });
  }

  function openPage(pno) {
    QaidaPlayer.stop();
    currentPageNumber = pno;

    var pageData = getPageData(pno);
    if (!pageData) {
      showToast('Page ' + pno + ' abhi available nahi hai');
      return;
    }

    // Determine available modes for this page
    var hasHijje = false;
    var hasRawan = false;

    pageData.blocks.forEach(function(b) {
      if (b.type === 'section' && b.tracks) {
        if (b.tracks.hijje) hasHijje = true;
        if (b.tracks.rawan) hasRawan = true;
      }
    });

    if (hasHijje && !hasRawan) {
      currentMode = 'hijje';
    } else if (hasRawan && !hasHijje) {
      currentMode = 'rawan';
    } else if (!hasHijje && !hasRawan) {
      currentMode = 'rawan';
    }

    renderLessonScreen(pageData, hasHijje && hasRawan);
    showScreen('screenLesson');
  }

  function renderLessonScreen(pageData, showModeToggle) {
    // 1. Title bar
    var lessonTitleEl = document.getElementById('lessonTitle');
    var pills = [];
    pageData.blocks.forEach(function(b) {
      if (b.type === 'lesson' && b.pills) {
        pills.push(b.pills.join(' · '));
      }
    });
    lessonTitleEl.textContent = pills.length ? pills.join(' · ') : ('Page ' + pageData.page);

    // 2. Hijje / Rawaan segmented control
    var segMode = document.getElementById('segMode');
    if (segMode) {
      if (showModeToggle) {
        segMode.style.display = 'inline-flex';
        var btnHijje = document.getElementById('btnModeHijje');
        var btnRawan = document.getElementById('btnModeRawan');
        if (btnHijje && btnRawan) {
          btnHijje.className = 'btn' + (currentMode === 'hijje' ? ' on' : ' inactive');
          btnRawan.className = 'btn' + (currentMode === 'rawan' ? ' on' : ' inactive');
        }
      } else {
        segMode.style.display = 'none';
      }
    }

    // 3. Left Sidebar: Notes & Explanation
    var sideNotesContainer = document.getElementById('sideNotes');
    var sideHeadingEl = document.getElementById('sideHeading');
    sideNotesContainer.innerHTML = '';

    var mainTitle = '';
    pageData.blocks.forEach(function(b) {
      if (b.type === 'title') {
        if (!mainTitle) mainTitle = b.text;
        var tEl = document.createElement('h3');
        tEl.textContent = b.text;
        sideNotesContainer.appendChild(tEl);
      } else if (b.type === 'note') {
        var nEl = document.createElement('div');
        nEl.textContent = b.text;
        sideNotesContainer.appendChild(nEl);
      }
    });
    sideHeadingEl.textContent = mainTitle || 'Hidayat';

    // Reset Now Playing Box
    var bigW = document.getElementById('bigW');
    var nowSay = document.getElementById('nowSay');
    var stepsEl = document.getElementById('stepsContainer');
    if (bigW) bigW.innerHTML = '<span class="L" style="color:#c9b89a">...</span>';
    if (nowSay) nowSay.textContent = 'Harf chunein';
    if (stepsEl) stepsEl.innerHTML = '';

    // 4. Right Sheet: Sections & Tiles
    var sheetContainer = document.getElementById('lessonSheet');
    sheetContainer.innerHTML = '';

    pagePlayableItems = [];
    var colorIndex = 0;

    pageData.blocks.forEach(function(block, blockIndex) {
      if (block.type !== 'section') return;

      var secHeading = document.createElement('div');
      secHeading.className = 'sec';
      secHeading.textContent = block.heading;
      sheetContainer.appendChild(secHeading);

      var isLines = (block.kind === 'lines');
      var gridEl = document.createElement('div');
      gridEl.className = isLines ? 'lines-wrap' : 'grid';

      if (!isLines) {
        var cols = block.cols || 4;
        gridEl.style.gridTemplateColumns = 'repeat(' + cols + ', 1fr)';
      }

      var items = block.items || [];
      items.forEach(function(item) {
        var pal = PASTEL_PALETTE[colorIndex % PASTEL_PALETTE.length];
        colorIndex++;

        var tile = document.createElement('div');
        var clusters = QaidaArabic.splitClusters(item.t);
        var isWord = clusters.length > 1;

        tile.className = (isLines ? 'line' : 'tile') + (isWord ? ' word' : ' single');
        tile.style.background = pal.bg;
        tile.style.color = pal.text;
        tile.setAttribute('tabindex', '0');

        // Render Arabic with shaped letter spans
        var arabicHtml = QaidaArabic.renderShapedWord(item.t);
        tile.innerHTML = '<span class="ar hw">' + arabicHtml + '</span>';

        item.el = tile;

        var playable = QaidaPlayer.hasAudio(item, currentMode);
        if (!playable) {
          tile.classList.add('mute');
        } else {
          pagePlayableItems.push(item);
        }

        tile.addEventListener('click', function() {
          if (!QaidaPlayer.hasAudio(item, currentMode)) {
            showToast('Is sabaq ki audio jald aa rahi hai, In shaa Allah');
            return;
          }
          QaidaPlayer.playItem(item, currentMode);
        });

        gridEl.appendChild(tile);
      });

      sheetContainer.appendChild(gridEl);
    });

    // 5. Footer information & Progress
    updateFooter();
  }

  function updateFooter(curItemNum, totalItems) {
    var footText = document.getElementById('footText');
    var footProg = document.getElementById('footProg');

    if (curItemNum && totalItems) {
      footText.innerHTML = '&#9835; ' + curItemNum + ' / ' + totalItems + ' baj raha hai';
      var pct = Math.round((curItemNum / totalItems) * 100);
      footProg.style.width = pct + '%';
    } else {
      footText.textContent = 'Page ' + currentPageNumber + ' / 75';
      var pagePct = Math.round((currentPageNumber / 75) * 100);
      footProg.style.width = pagePct + '%';
    }
  }

  /* ============================================================
     EVENT LISTENERS & BINDINGS
     ============================================================ */
  function setupEvents() {
    // Top bar Wapas button
    document.getElementById('btnBack').addEventListener('click', function() {
      QaidaPlayer.stop();
      showScreen('screenHome');
      if (currentActiveCardEl) {
        QaidaNav.setFocus(currentActiveCardEl);
      }
    });

    // Poora page button
    var btnPlayPage = document.getElementById('btnPlayPage');
    btnPlayPage.addEventListener('click', function() {
      QaidaPlayer.togglePlayPage(pagePlayableItems, currentMode, function() {
        markPageCompleted(currentPageNumber);
        showToast('Mashaa Allah! Sabaq mukammal hua ★');
      });
    });

    // Loop button
    var btnLoop = document.getElementById('btnLoop');
    btnLoop.addEventListener('click', function() {
      var newMode = QaidaPlayer.cycleLoop();
      btnLoop.textContent = '⟲ Loop: ' + newMode;
      btnLoop.classList.toggle('on', newMode !== 'off');
    });

    // Speed button
    var btnSpeed = document.getElementById('btnSpeed');
    btnSpeed.addEventListener('click', function() {
      var newSpeed = QaidaPlayer.cycleSpeed();
      btnSpeed.textContent = 'Raftaar ' + newSpeed + 'x';
    });

    // Hijje / Rawaan segmented control
    document.getElementById('btnModeHijje').addEventListener('click', function() {
      if (currentMode !== 'hijje') {
        currentMode = 'hijje';
        openPage(currentPageNumber);
      }
    });

    document.getElementById('btnModeRawan').addEventListener('click', function() {
      if (currentMode !== 'rawan') {
        currentMode = 'rawan';
        openPage(currentPageNumber);
      }
    });

    // Footer Pichla / Agla page buttons
    document.getElementById('btnPrevPage').addEventListener('click', function() {
      var allPages = getAvailablePageNumbers();
      var idx = allPages.indexOf(currentPageNumber);
      if (idx > 0) {
        openPage(allPages[idx - 1]);
      } else {
        showToast('Ye pehla sabaq hai');
      }
    });

    document.getElementById('btnNextPage').addEventListener('click', function() {
      var allPages = getAvailablePageNumbers();
      var idx = allPages.indexOf(currentPageNumber);
      if (idx !== -1 && idx < allPages.length - 1) {
        openPage(allPages[idx + 1]);
      } else {
        showToast('Agla sabaq jald aa raha hai, In shaa Allah');
      }
    });

    // Player state observer
    QaidaPlayer.onStateChange(function(state) {
      if (state.isPagePlaying) {
        btnPlayPage.innerHTML = '&#10074;&#10074; Rokein';
        btnPlayPage.className = 'btn on';
      } else {
        btnPlayPage.innerHTML = '&#9654; Poora page';
        btnPlayPage.className = 'btn go';
      }
    });

    QaidaPlayer.onProgress(function(cur, tot) {
      updateFooter(cur, tot);
    });

    // Navigation back key binding
    QaidaNav.onBack(function() {
      var lessonScreen = document.getElementById('screenLesson');
      if (lessonScreen && lessonScreen.classList.contains('active')) {
        QaidaPlayer.stop();
        showScreen('screenHome');
        if (currentActiveCardEl) {
          QaidaNav.setFocus(currentActiveCardEl);
        }
        return true; // Handled back in app
      }
      return false; // Exit app
    });

    // Play/Pause media key binding
    QaidaNav.onPlayPause(function() {
      var lessonScreen = document.getElementById('screenLesson');
      if (lessonScreen && lessonScreen.classList.contains('active')) {
        btnPlayPage.click();
      }
    });
  }

  // Initial load
  function init() {
    renderHomeCards();
    setupEvents();

    var hashMatch = window.location.hash.match(/#p(\d+)/);
    var queryMatch = window.location.search.match(/[?&]p=(\d+)/);
    var initialPage = hashMatch ? parseInt(hashMatch[1], 10) : (queryMatch ? parseInt(queryMatch[1], 10) : null);

    if (initialPage) {
      openPage(initialPage);
    } else {
      showScreen('screenHome');
    }
  }

  window.openPage = openPage;
  window.addEventListener('DOMContentLoaded', init);

})(window);
