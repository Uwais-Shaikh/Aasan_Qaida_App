// Audio Playback Engine, Per-letter Synchronization, Loop & Speed Controller

(function(window) {
  'use strict';

  var audio = new Audio();
  audio.preload = 'auto';

  var GITHUB_AUDIO_BASE = 'https://raw.githubusercontent.com/Uwais-Shaikh/Aasan_Qaida_App/main/web/audio/';

  function getAudioBase() {
    if (window.QAIDA_AUDIO_BASE) return window.QAIDA_AUDIO_BASE;
    var proto = window.location && window.location.protocol;
    var host = (window.location && window.location.hostname) || '';
    if (proto === 'file:' || host === 'localhost' || host === '127.0.0.1' || host === '::1') {
      return 'audio/';
    }
    return GITHUB_AUDIO_BASE;
  }

  // Loop modes: 0 = off, 1 = item, 2 = page
  var LOOP_MODES = ['off', 'ek lafz', 'poora page'];
  var loopModeIndex = 0;

  // Speeds: 0.75, 1.0, 1.25
  var SPEEDS = [0.75, 1.0, 1.25];
  var speedIndex = 1;

  var currentItem = null;
  var isPlaying = false;
  var isPagePlaying = false;
  var isRulePlaying = false;
  var currentRuleKey = null;
  var pageItems = [];
  var pageItemIndex = -1;
  var pageDelayTimer = null;
  var animFrameId = null;

  var onStateChangeCallbacks = [];
  var onProgressCallbacks = [];

  function hasRule(key) {
    if (!key) return false;
    var rules = window.QAIDA_RULES || {};
    return !!rules[key];
  }

  function hasIntro(key) {
    if (!key) return false;
    var intros = window.QAIDA_INTROS || {};
    return !!intros[key];
  }

  function playRule(key, onEndedCallback, fileName, promptLabel) {
    if (!key) return;
    var keepPagePlaying = isPagePlaying;
    stop();
    if (keepPagePlaying) {
      isPagePlaying = true;
    }

    isRulePlaying = true;
    isPlaying = true;
    currentRuleKey = key;

    var ruleCard = document.getElementById('ruleCard');
    if (ruleCard) {
      ruleCard.classList.add('playing');
    }

    var bigW = document.getElementById('bigW');
    var nowSay = document.getElementById('nowSay');
    var stepsEl = document.getElementById('stepsContainer');

    if (bigW) {
      bigW.className = 'big ar';
      bigW.innerHTML = '<span class="ar" style="font-size:36px;color:#993C1D">قاعدہ / ہدایت</span>';
    }
    if (nowSay) {
      nowSay.textContent = promptLabel || 'Qayda sun rahe hain...';
    }

    audio.src = getAudioBase() + key + '/' + (fileName || 'rule.mp3');
    setSpeed(SPEEDS[speedIndex]);

    audio.onended = function() {
      if (ruleCard) ruleCard.classList.remove('playing');
      isRulePlaying = false;
      currentRuleKey = null;
      if (typeof onEndedCallback === 'function') {
        onEndedCallback();
      } else {
        isPlaying = false;
        notifyState();
      }
    };

    audio.onerror = function() {
      if (ruleCard) ruleCard.classList.remove('playing');
      isRulePlaying = false;
      currentRuleKey = null;
      isPlaying = false;
      notifyState();
      if (typeof onEndedCallback === 'function') {
        onEndedCallback();
      }
    };

    var p = audio.play();
    if (p !== undefined) {
      p.catch(function(err) {
        console.warn('Rule play error:', err);
      });
    }
    notifyState();
  }

  function setSpeed(spd) {
    if (audio) {
      audio.playbackRate = spd;
      audio.preservesPitch = true;
      audio.mozPreservesPitch = true;
      audio.webkitPreservesPitch = true;
    }
  }

  function cycleSpeed() {
    speedIndex = (speedIndex + 1) % SPEEDS.length;
    var spd = SPEEDS[speedIndex];
    setSpeed(spd);
    notifyState();
    return spd;
  }

  function cycleLoop() {
    loopModeIndex = (loopModeIndex + 1) % LOOP_MODES.length;
    notifyState();
    return LOOP_MODES[loopModeIndex];
  }

  function hasAudio(item, mode) {
    if (!item || !item.a) return false;
    var trackInfo = (item.a && item.a[mode]) || (item.a && (item.a['rawan'] || item.a['hijje']));
    if (!trackInfo) return false;
    var key = trackInfo[0];
    var idx = trackInfo[1];
    var counts = window.QAIDA_AUDIO || {};
    var totalClips = counts[key] || 0;
    return idx < totalClips;
  }

  function getAudioUrl(item, mode) {
    if (!item || !item.a) return null;
    var trackInfo = (item.a && item.a[mode]) || (item.a && (item.a['rawan'] || item.a['hijje']));
    if (!trackInfo) return null;
    return getAudioBase() + trackInfo[0] + '/' + trackInfo[1] + '.mp3';
  }

  function stop() {
    if (pageDelayTimer) {
      clearTimeout(pageDelayTimer);
      pageDelayTimer = null;
    }
    if (animFrameId) {
      cancelAnimationFrame(animFrameId);
      animFrameId = null;
    }
    if (isRulePlaying) {
      isRulePlaying = false;
      currentRuleKey = null;
      var ruleCard = document.getElementById('ruleCard');
      if (ruleCard) ruleCard.classList.remove('playing');
    }
    try {
      audio.pause();
      audio.currentTime = 0;
    } catch (e) {}

    isPlaying = false;
    isPagePlaying = false;
    clearTileHighlight(currentItem);
    currentItem = null;
    notifyState();
  }

  function clearTileHighlight(item) {
    if (!item || !item.el) return;
    item.el.classList.remove('play');
    var hw = item.el.querySelector('.hw');
    if (hw) {
      hw.classList.remove('all');
      var letters = hw.querySelectorAll('.L');
      for (var i = 0; i < letters.length; i++) {
        letters[i].className = 'L';
      }
    }
  }

  function startSyncLoop(item, parts) {
    if (animFrameId) cancelAnimationFrame(animFrameId);

    var clusters = QaidaArabic.splitClusters(item.t);
    var letterCount = clusters.length;

    var tileHw = item.el ? item.el.querySelector('.hw') : null;
    var bigW = document.getElementById('bigW');
    var nowSay = document.getElementById('nowSay');
    var stepsEl = document.getElementById('stepsContainer');

    function updateFrame() {
      if (!isPlaying || !currentItem || currentItem !== item) return;

      var t = audio.currentTime;
      var curPart = null;
      var curPartIdx = -1;

      for (var i = 0; i < parts.length; i++) {
        var p = parts[i];
        if (t >= p.start && t < p.end) {
          curPart = p;
          curPartIdx = i;
          break;
        }
      }

      if (!curPart && parts.length > 0) {
        if (t >= parts[parts.length - 1].end) {
          curPart = parts[parts.length - 1];
          curPartIdx = parts.length - 1;
        } else {
          curPart = parts[0];
          curPartIdx = 0;
        }
      }

      if (curPart) {
        var isWhole = !!curPart.whole;
        var activeLetters = curPart.letters || [];

        // Update tile
        if (tileHw) {
          tileHw.classList.toggle('all', isWhole);
          var tileSpans = tileHw.querySelectorAll('.L');
          for (var k = 0; k < tileSpans.length; k++) {
            var isCur = activeLetters.indexOf(k) !== -1;
            var isPast = !isWhole && (k < activeLetters[0]);
            tileSpans[k].className = 'L' + (isWhole ? '' : isPast ? ' d' : isCur ? ' c' : '');
          }
        }

        // Update say text only if in hijje mode
        if (nowSay && curPart.say && (currentItem && currentItem.isHijje)) {
          nowSay.textContent = curPart.say;
        }
      }

      animFrameId = requestAnimationFrame(updateFrame);
    }

    animFrameId = requestAnimationFrame(updateFrame);
  }

  function playItem(item, mode, onEndedCallback) {
    if (!item) return;

    if (!hasAudio(item, mode)) {
      if (typeof window.showToast === 'function') {
        window.showToast('Is sabaq ki audio jald aa rahi hai, In shaa Allah');
      }
      return;
    }

    if (currentItem && currentItem !== item) {
      clearTileHighlight(currentItem);
    }

    currentItem = item;
    item.isHijje = (mode === 'hijje');
    isPlaying = true;

    // Highlight playing tile
    if (item.el) {
      item.el.classList.add('play');
      item.el.classList.remove('done');
      try {
        item.el.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'nearest' });
      } catch (e) {}
    }

    // Populate Now Playing Box cleanly without breaking Arabic letters
    var bigW = document.getElementById('bigW');
    var nowSay = document.getElementById('nowSay');

    if (bigW) {
      bigW.className = 'big ar';
      var text = item.t || '';
      var cleanChars = text.replace(/[\u064B-\u065F\u0670\u06D6-\u06ED\s]/g, '').length;
      var fs = 72;
      if (cleanChars > 16) fs = 34;
      else if (cleanChars > 10) fs = 42;
      else if (cleanChars > 5) fs = 54;
      else if (cleanChars > 2) fs = 64;

      bigW.innerHTML = '<span class="ar" style="font-size:' + fs + 'px">' + text + '</span>';
    }
    if (nowSay) {
      var clusters = QaidaArabic.splitClusters(item.t);
      if (clusters.length === 1) {
        nowSay.textContent = QaidaArabic.describeCluster(clusters[0] || item.t);
      } else {
        nowSay.textContent = '';
      }
    }

    var url = getAudioUrl(item, mode);
    audio.src = url;
    setSpeed(SPEEDS[speedIndex]);

    var isHijje = (mode === 'hijje');

    audio.onloadedmetadata = function() {
      var dur = audio.duration || 2.0;

      // Look up timing parts: item.parts -> window.QAIDA_TIMINGS -> generated
      var parts = item.parts;
      var trackInfo = item.a && (item.a[mode] || item.a['hijje'] || item.a['rawan']);
      if (!parts && window.QAIDA_TIMINGS && trackInfo) {
        var key = trackInfo[0];
        var idx = String(trackInfo[1]);
        if (window.QAIDA_TIMINGS[key] && window.QAIDA_TIMINGS[key][idx]) {
          parts = window.QAIDA_TIMINGS[key][idx];
        }
      }
      if (!parts) {
        parts = QaidaArabic.generateDefaultParts(item.t, dur, isHijje);
      }

      startSyncLoop(item, parts);
    };

    audio.onended = function() {
      if (animFrameId) {
        cancelAnimationFrame(animFrameId);
        animFrameId = null;
      }

      if (item.el) {
        item.el.classList.remove('play');
        item.el.classList.add('done');
      }

      var loopState = LOOP_MODES[loopModeIndex];

      if (loopState === 'ek lafz') {
        // Repeat current item
        pageDelayTimer = setTimeout(function() {
          playItem(item, mode, onEndedCallback);
        }, 300);
        return;
      }

      if (typeof onEndedCallback === 'function') {
        onEndedCallback();
      } else {
        isPlaying = false;
        notifyState();
      }
    };

    audio.onerror = function() {
      if (animFrameId) cancelAnimationFrame(animFrameId);
      if (item.el) item.el.classList.remove('play');
      isPlaying = false;
      notifyState();
      if (typeof window.showToast === 'function') {
        window.showToast('Audio chalane me masla hua');
      }
    };

    var playPromise = audio.play();
    if (playPromise !== undefined) {
      playPromise.catch(function(err) {
        console.warn('Audio play prevented:', err);
      });
    }

    notifyState();
  }

  function playPage(items, mode, onComplete, ruleKey) {
    stop();
    if (!items || !items.length) return;

    pageItems = items;
    isPagePlaying = true;
    isPlaying = true;
    pageItemIndex = 0;

    function nextItem() {
      if (!isPagePlaying) return;

      if (pageItemIndex >= pageItems.length) {
        // Finished the page!
        var loopState = LOOP_MODES[loopModeIndex];
        if (loopState === 'poora page') {
          pageItemIndex = 0;
          pageDelayTimer = setTimeout(nextItem, 500);
          return;
        }

        isPagePlaying = false;
        isPlaying = false;
        notifyState();
        if (typeof onComplete === 'function') {
          onComplete();
        }
        return;
      }

      var it = pageItems[pageItemIndex];
      notifyProgress(pageItemIndex + 1, pageItems.length);

      playItem(it, mode, function() {
        pageItemIndex++;
        if (isPagePlaying) {
          pageDelayTimer = setTimeout(nextItem, 400); // 400 ms gap as in requirement 6
        }
      });
    }

    if (ruleKey && hasIntro(ruleKey)) {
      playRule(ruleKey, function() {
        if (!isPagePlaying) return;
        pageDelayTimer = setTimeout(nextItem, 600);
      }, 'intro.mp3', mode === 'hijje' ? 'Hijje shuru ho rahe hain...' : 'Rawaan shuru ho raha hai...');
      notifyState();
      return;
    }

    if (mode === 'rawan' && ruleKey && hasRule(ruleKey)) {
      playRule(ruleKey, function() {
        if (!isPagePlaying) return;
        pageDelayTimer = setTimeout(nextItem, 600);
      }, 'rule.mp3', 'Rawaan shuru ho raha hai...');
      notifyState();
      return;
    }

    nextItem();
    notifyState();
  }

  function togglePlayPage(items, mode, onComplete, ruleKey) {
    if (isPagePlaying || isRulePlaying) {
      stop();
    } else {
      playPage(items, mode, onComplete, ruleKey);
    }
  }

  function notifyState() {
    for (var i = 0; i < onStateChangeCallbacks.length; i++) {
      try {
        onStateChangeCallbacks[i]({
          isPlaying: isPlaying,
          isPagePlaying: isPagePlaying,
          isRulePlaying: isRulePlaying,
          speed: SPEEDS[speedIndex],
          loopMode: LOOP_MODES[loopModeIndex]
        });
      } catch (e) {}
    }
  }

  function notifyProgress(current, total) {
    for (var i = 0; i < onProgressCallbacks.length; i++) {
      try {
        onProgressCallbacks[i](current, total);
      } catch (e) {}
    }
  }

  // Global pause called by Android MainActivity onPause()
  window.qaidaPause = function() {
    stop();
  };

  window.QaidaPlayer = {
    playItem: playItem,
    playRule: playRule,
    hasRule: hasRule,
    playPage: playPage,
    togglePlayPage: togglePlayPage,
    stop: stop,
    cycleSpeed: cycleSpeed,
    cycleLoop: cycleLoop,
    hasAudio: hasAudio,
    getSpeed: function() { return SPEEDS[speedIndex]; },
    getLoopMode: function() { return LOOP_MODES[loopModeIndex]; },
    isPlaying: function() { return isPlaying; },
    isPagePlaying: function() { return isPagePlaying; },
    isRulePlaying: function() { return isRulePlaying; },
    onStateChange: function(fn) { onStateChangeCallbacks.push(fn); },
    onProgress: function(fn) { onProgressCallbacks.push(fn); }
  };

})(window);
