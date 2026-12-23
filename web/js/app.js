// Main Application Controller: Screen routing, Page rendering, and State management

(function(window) {
  'use strict';

  var currentScreenNumber = 1;
  var currentMode = 'rawan';
  var currentActiveCardEl = null;
  var pagePlayableItems = [];
  var toastTimer = null;

  // Completed screens store in localStorage
  function getCompletedScreens() {
    try {
      var raw = localStorage.getItem('qaida_completed_screens');
      return raw ? JSON.parse(raw) : [];
    } catch (e) {
      return [];
    }
  }

  function markScreenCompleted(sno) {
    try {
      var list = getCompletedScreens();
      if (list.indexOf(sno) === -1) {
        list.push(sno);
        localStorage.setItem('qaida_completed_screens', JSON.stringify(list));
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
      if (window.QaidaNav) {
        QaidaNav.resetFocus(target);
      }
    }
  }

  /* ============================================================
     RENDER HOME SCREEN
     ============================================================ */
  function renderHomeCards() {
    var container = document.getElementById('homeCards');
    if (!container) return;
    container.innerHTML = '';

    var data = window.QAIDA_APP_DATA;
    var cards = (data && data.homeCards) || [];
    var completed = getCompletedScreens();

    for (var i = 0; i < cards.length; i++) {
      var item = cards[i];
      var isDone = completed.indexOf(item.targetScreen) !== -1;

      var card = document.createElement('div');
      card.className = 'card' + (isDone ? ' completed' : '');
      card.style.background = item.bg;
      card.style.color = item.text;
      card.setAttribute('tabindex', '0');

      card.innerHTML =
        '<span class="star">&#9733;</span>' +
        '<span class="ar">' + item.ar + '</span>' +
        '<span class="n">' + item.n + '</span>' +
        '<span class="t">' + item.t + '</span>';

      (function(targetScreen, cardEl) {
        cardEl.addEventListener('click', function() {
          currentActiveCardEl = cardEl;
          openScreen(targetScreen);
        });
        cardEl.addEventListener('keydown', function(e) {
          if (e.key === 'Enter' || e.keyCode === 13) {
            currentActiveCardEl = cardEl;
            openScreen(targetScreen);
          }
        });
      })(item.targetScreen, card);

      container.appendChild(card);
    }
  }

  /* ============================================================
     RENDER LESSON / SCREEN
     ============================================================ */
  function getScreenData(sno) {
    var data = window.QAIDA_APP_DATA;
    var screens = (data && data.screens) || [];
    if (sno >= 1 && sno <= screens.length) {
      return screens[sno - 1];
    }
    return screens[0] || null;
  }

  function openScreen(sno) {
    if (window.QaidaPlayer) {
      QaidaPlayer.stop();
    }
    currentScreenNumber = sno;

    var screenData = getScreenData(sno);
    if (!screenData) {
      showToast('Screen ' + sno + ' abhi available nahi hai');
      return;
    }

    // Determine available modes for this screen
    var modes = screenData.modes || [];
    var hasHijje = modes.indexOf('hijje') !== -1;
    var hasRawan = modes.indexOf('rawan') !== -1;

    if (hasHijje && !hasRawan) {
      currentMode = 'hijje';
    } else if (hasRawan && !hasHijje) {
      currentMode = 'rawan';
    } else if (!hasHijje && !hasRawan) {
      currentMode = 'rawan';
    }

    renderLessonScreen(screenData, hasHijje && hasRawan);
    showScreen('screenLesson');
  }

  function renderLessonScreen(screenData, showModeToggle) {
    // 1. Title bar
    var lessonTitleEl = document.getElementById('lessonTitle');
    if (lessonTitleEl) {
      lessonTitleEl.textContent = screenData.title;
    }

    // 2. Hijje / Rawaan segmented control
    var segMode = document.getElementById('segMode');
    if (segMode) {
      if (showModeToggle) {
        segMode.style.display = 'inline-flex';
        updateModeButtons();
      } else {
        segMode.style.display = 'none';
      }
    }

    // 3. Left Sidebar: Notes & Explanation
    var sideNotesContainer = document.getElementById('sideNotes');
    if (sideNotesContainer) {
      sideNotesContainer.innerHTML = screenData.sideHtml || '';

      // Wire up Qayda Sunein button
      var btnRule = sideNotesContainer.querySelector('#btnPlayRule');
      if (btnRule) {
        btnRule.onclick = function(e) {
          e.stopPropagation();
          var ruleTrack = getModeRuleTrack(screenData, currentMode) || btnRule.getAttribute('data-track');
          if (QaidaPlayer.isRulePlaying()) {
            QaidaPlayer.stop();
          } else {
            QaidaPlayer.playRule(ruleTrack);
          }
        };
      }
    }

    // Reset Now Playing Box
    var bigW = document.getElementById('bigW');
    var nowSay = document.getElementById('nowSay');
    if (bigW) bigW.innerHTML = '<span class="ar" style="color:#c9b89a;font-size:36px">...</span>';
    if (nowSay) nowSay.textContent = 'Harf chunein';

    // 4. Right Sheet: Sections & Tiles
    var sheetContainer = document.getElementById('lessonSheet');
    if (sheetContainer) {
      sheetContainer.innerHTML = screenData.sheetHtml || '';
      pagePlayableItems = attachTiles(sheetContainer, screenData);
    }

    // 5. Footer info
    updateFooter();
  }

  function getModeRuleTrack(screenData, mode) {
    if (!screenData) return null;
    var items = screenData.items || [];
    for (var i = 0; i < items.length; i++) {
      var a = items[i].a;
      if (a && a[mode] && a[mode][0]) {
        return a[mode][0];
      }
    }
    return screenData.primaryTrack || null;
  }

  function updateModeButtons() {
    var btnHijje = document.getElementById('btnModeHijje');
    var btnRawan = document.getElementById('btnModeRawan');
    if (btnHijje && btnRawan) {
      btnHijje.className = 'btn' + (currentMode === 'hijje' ? ' on' : ' inactive');
      btnRawan.className = 'btn' + (currentMode === 'rawan' ? ' on' : ' inactive');
    }
  }

  function attachTiles(sheetContainer, screenData) {
    var playableList = [];
    var tiles = sheetContainer.querySelectorAll('.tile, .line');

    tiles.forEach(function(tileEl) {
      var isMute = tileEl.classList.contains('mute');
      var t = tileEl.getAttribute('data-t') || tileEl.textContent.trim();

      var audioHijje = tileEl.getAttribute('data-audio-hijje');
      var audioRawan = tileEl.getAttribute('data-audio-rawan');
      var track = tileEl.getAttribute('data-track');
      var idx = parseInt(tileEl.getAttribute('data-idx'), 10);

      var aMap = {};
      if (audioHijje) {
        var spH = audioHijje.split('/');
        aMap.hijje = [spH[0], parseInt(spH[1], 10)];
      }
      if (audioRawan) {
        var spR = audioRawan.split('/');
        aMap.rawan = [spR[0], parseInt(spR[1], 10)];
      }
      if (!aMap.hijje && !aMap.rawan && track && !isNaN(idx)) {
        aMap.rawan = [track, idx];
        aMap.hijje = [track, idx];
      }

      var itemObj = {
        t: t,
        a: aMap,
        el: tileEl
      };
      tileEl._qaidaItem = itemObj;

      if (!isMute && QaidaPlayer.hasAudio(itemObj, currentMode)) {
        playableList.push(itemObj);
      }

      tileEl.addEventListener('click', function(e) {
        e.stopPropagation();
        if (tileEl.classList.contains('mute') || !QaidaPlayer.hasAudio(itemObj, currentMode)) {
          showToast('Is sabaq ki audio jald aa rahi hai, In shaa Allah');
          return;
        }
        QaidaPlayer.playItem(itemObj, currentMode);
      });

      tileEl.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' || e.keyCode === 13) {
          e.stopPropagation();
          if (tileEl.classList.contains('mute') || !QaidaPlayer.hasAudio(itemObj, currentMode)) {
            showToast('Is sabaq ki audio jald aa rahi hai, In shaa Allah');
            return;
          }
          QaidaPlayer.playItem(itemObj, currentMode);
        }
      });
    });

    return playableList;
  }

  function updateFooter(curItemNum, totalItems) {
    var footText = document.getElementById('footText');
    var footProg = document.getElementById('footProg');
    var totalScreens = (window.QAIDA_APP_DATA && window.QAIDA_APP_DATA.totalScreens) || 85;
    var screenData = getScreenData(currentScreenNumber);
    var bookPage = screenData ? screenData.bookPage : currentScreenNumber;

    if (curItemNum && totalItems) {
      footText.innerHTML = '&#9835; ' + curItemNum + ' / ' + totalItems + ' baj raha hai &nbsp; (Screen ' + currentScreenNumber + ' / ' + totalScreens + ')';
      var pct = Math.round((curItemNum / totalItems) * 100);
      footProg.style.width = pct + '%';
    } else {
      footText.textContent = 'Kitab page ' + bookPage + ' · Screen ' + currentScreenNumber + ' / ' + totalScreens;
      var screenPct = Math.round((currentScreenNumber / totalScreens) * 100);
      footProg.style.width = screenPct + '%';
    }
  }

  /* ============================================================
     THEME MANAGEMENT (Rangeen Mode vs B&W Mode)
     ============================================================ */
  function applyTheme(isBW) {
    var btnHome = document.getElementById('btnThemeHome');
    var btnLesson = document.getElementById('btnThemeLesson');
    if (isBW) {
      document.body.classList.add('theme-bw');
      if (btnHome) {
        btnHome.textContent = '🎨 Rangeen';
        btnHome.title = 'Switch to Color Mode (Shortcut: B)';
      }
      if (btnLesson) {
        btnLesson.textContent = '🎨 Rangeen';
        btnLesson.title = 'Switch to Color Mode (Shortcut: B)';
      }
    } else {
      document.body.classList.remove('theme-bw');
      if (btnHome) {
        btnHome.textContent = '🌓 B&W Mode';
        btnHome.title = 'Switch to B&W Mode (Shortcut: B)';
      }
      if (btnLesson) {
        btnLesson.textContent = '🌓 B&W Mode';
        btnLesson.title = 'Switch to B&W Mode (Shortcut: B)';
      }
    }
    try {
      localStorage.setItem('qaida_app_theme', isBW ? 'bw' : 'color');
    } catch (e) {}
  }

  function toggleTheme() {
    var isCurrentBW = document.body.classList.contains('theme-bw');
    applyTheme(!isCurrentBW);
    showToast(!isCurrentBW ? 'B&W Mode chalu kiya gaya' : 'Rangeen Mode chalu kiya gaya');
  }

  /* ============================================================
     EVENT LISTENERS & BINDINGS
     ============================================================ */
  function setupEvents() {
    // Theme toggle buttons (Home & Lesson screen)
    var btnThemeHome = document.getElementById('btnThemeHome');
    if (btnThemeHome) {
      btnThemeHome.addEventListener('click', toggleTheme);
    }
    var btnThemeLesson = document.getElementById('btnThemeLesson');
    if (btnThemeLesson) {
      btnThemeLesson.addEventListener('click', toggleTheme);
    }

    // Top bar Wapas button
    document.getElementById('btnBack').addEventListener('click', function() {
      QaidaPlayer.stop();
      showScreen('screenHome');
      if (currentActiveCardEl && window.QaidaNav) {
        QaidaNav.setFocus(currentActiveCardEl);
      }
    });

    // Poora page button
    var btnPlayPage = document.getElementById('btnPlayPage');
    btnPlayPage.addEventListener('click', function() {
      var screenData = getScreenData(currentScreenNumber);
      var pTrack = getModeRuleTrack(screenData, currentMode);
      QaidaPlayer.togglePlayPage(pagePlayableItems, currentMode, function() {
        markScreenCompleted(currentScreenNumber);
        showToast('Mashaa Allah! Sabaq mukammal hua ★');
      }, pTrack);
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

    function switchAndPlayMode(mode) {
      var changed = currentMode !== mode;
      currentMode = mode;
      updateModeButtons();
      var sheetContainer = document.getElementById('lessonSheet');
      var screenData = getScreenData(currentScreenNumber);
      if (changed && sheetContainer && screenData) {
        pagePlayableItems = attachTiles(sheetContainer, screenData);
      }
      var pTrack = getModeRuleTrack(screenData, currentMode);
      if (changed) {
        QaidaPlayer.playPage(pagePlayableItems, currentMode, function() {
          markScreenCompleted(currentScreenNumber);
          showToast('Mashaa Allah! Sabaq mukammal hua ★');
        }, pTrack);
      } else {
        QaidaPlayer.togglePlayPage(pagePlayableItems, currentMode, function() {
          markScreenCompleted(currentScreenNumber);
          showToast('Mashaa Allah! Sabaq mukammal hua ★');
        }, pTrack);
      }
    }

    // Hijje button
    var btnHijje = document.getElementById('btnModeHijje');
    if (btnHijje) {
      btnHijje.addEventListener('click', function() {
        switchAndPlayMode('hijje');
      });
    }

    // Rawaan button
    var btnRawan = document.getElementById('btnModeRawan');
    if (btnRawan) {
      btnRawan.addEventListener('click', function() {
        switchAndPlayMode('rawan');
      });
    }

    // Prev / Next page buttons
    var totalScreens = (window.QAIDA_APP_DATA && window.QAIDA_APP_DATA.totalScreens) || 85;

    document.getElementById('btnPrevPage').addEventListener('click', function() {
      if (currentScreenNumber > 1) {
        openScreen(currentScreenNumber - 1);
      } else {
        showToast('Ye pehla sabaq hai');
      }
    });

    document.getElementById('btnNextPage').addEventListener('click', function() {
      if (currentScreenNumber < totalScreens) {
        openScreen(currentScreenNumber + 1);
      } else {
        showToast('Aap aakhiri sabaq par hain!');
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

      var btnRule = document.getElementById('btnPlayRule');
      if (btnRule) {
        if (state.isRulePlaying) {
          btnRule.innerHTML = '<span class="icon">&#9632;</span> <span class="txt">Rokhein</span>';
        } else {
          btnRule.innerHTML = '<span class="icon">&#128266;</span> <span class="txt">Qayda Sunein</span>';
        }
      }
    });

    QaidaPlayer.onProgress(function(cur, tot) {
      updateFooter(cur, tot);
    });

    // Navigation back key binding
    if (window.QaidaNav) {
      QaidaNav.onBack(function() {
        var lessonScreen = document.getElementById('screenLesson');
        if (lessonScreen && lessonScreen.classList.contains('active')) {
          QaidaPlayer.stop();
          showScreen('screenHome');
          if (currentActiveCardEl) {
            QaidaNav.setFocus(currentActiveCardEl);
          }
        }
      });
    }

    // Keyboard shortcuts (Arrow navigation, space, etc.)
    window.addEventListener('keydown', function(e) {
      if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA')) {
        return;
      }
      if (e.key === 'b' || e.key === 'B') {
        if (!e.ctrlKey && !e.metaKey && !e.altKey) {
          e.preventDefault();
          toggleTheme();
        }
      } else if (e.key === 'Backspace' || e.key === 'Escape') {
        var lessonScreen = document.getElementById('screenLesson');
        if (lessonScreen && lessonScreen.classList.contains('active')) {
          QaidaPlayer.stop();
          showScreen('screenHome');
          if (currentActiveCardEl && window.QaidaNav) {
            QaidaNav.setFocus(currentActiveCardEl);
          }
        }
      }
    });
  }

  /* ============================================================
     APPLICATION INIT
     ============================================================ */
  function init() {
    // Restore Theme Preference
    try {
      var savedTheme = localStorage.getItem('qaida_app_theme');
      if (savedTheme === 'bw') {
        applyTheme(true);
      } else {
        applyTheme(false);
      }
    } catch (e) {}

    renderHomeCards();
    setupEvents();
    showScreen('screenHome');
    // index.html?screen=N opens a lesson screen directly (handy for previews and testing)
    var m = /[?&]screen=(\d+)/.exec(window.location.search);
    if (m) openScreen(parseInt(m[1], 10));
  }

  // Expose API on window
  window.QaidaApp = {
    init: init,
    openScreen: openScreen,
    applyTheme: applyTheme,
    toggleTheme: toggleTheme,
    getCurrentScreen: function() { return currentScreenNumber; },
    getCurrentMode: function() { return currentMode; }
  };

  // Auto-init on DOMContentLoaded
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

})(window);
