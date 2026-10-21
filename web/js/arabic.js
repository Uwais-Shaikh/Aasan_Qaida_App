// Arabic Quranic text utilities: cluster splitting, Roman Urdu spelling generation, and HTML rendering

(function(window) {
  'use strict';

  var LETTER_NAMES = {
    'ا': 'alif', 'أ': 'alif', 'إ': 'alif', 'آ': 'alif madd', 'ٱ': 'alif',
    'ب': 'be',
    'ت': 'te', 'ة': 'te',
    'ث': 'se',
    'ج': 'jeem',
    'ح': 'haa',
    'خ': 'khaa',
    'د': 'daal',
    'ذ': 'zaal',
    'ر': 're',
    'ز': 'ze',
    'س': 'seen',
    'ش': 'sheen',
    'ص': 'suaad',
    'ض': 'zuaad',
    'ط': 'toe',
    'ظ': 'zoe',
    'ع': 'ain',
    'غ': 'ghain',
    'ف': 'fe',
    'ق': 'qaaf',
    'ك': 'kaaf', 'ک': 'kaaf',
    'ل': 'laam',
    'م': 'meem',
    'ن': 'noon',
    'و': 'waao', 'ؤ': 'waao hamza',
    'ه': 'haa', 'ہ': 'haa', 'ھ': 'haa',
    'ء': 'hamza', 'ئ': 'hamza',
    'ي': 'ye', 'ى': 'ye', 'ے': 'ye'
  };

  var LETTER_SOUNDS = {
    'ا': 'a', 'أ': 'a', 'إ': 'i', 'ء': 'a',
    'ب': 'b', 'ت': 't', 'ة': 't', 'ث': 's', 'ج': 'j', 'ح': 'h', 'خ': 'kh',
    'د': 'd', 'ذ': 'z', 'ر': 'r', 'ز': 'z', 'س': 's', 'ش': 'sh', 'ص': 's',
    'ض': 'z', 'ط': 't', 'ظ': 'z', 'ع': 'a', 'غ': 'gh', 'ف': 'f', 'ق': 'q',
    'ك': 'k', 'ک': 'k', 'ل': 'l', 'م': 'm', 'ن': 'n', 'و': 'w', 'ه': 'h',
    'ہ': 'h', 'ھ': 'h', 'ي': 'y', 'ى': 'a', 'ے': 'e'
  };

  // Combining marks regex
  var COMBINING_REGEX = /[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E8\u06EA-\u06ED]/;

  function isCombining(ch) {
    return COMBINING_REGEX.test(ch);
  }

  /**
   * Split an Arabic string into visual letter clusters (base consonant + following marks)
   */
  function splitClusters(text) {
    if (!text) return [];
    var clusters = [];
    var current = '';
    for (var i = 0; i < text.length; i++) {
      var ch = text[i];
      if (ch === ' ' || ch === '\u200C' || ch === '\u200D') {
        if (current) {
          clusters.push(current);
          current = '';
        }
        continue;
      }
      if (isCombining(ch)) {
        if (current) {
          current += ch;
        } else {
          current = ch;
        }
      } else {
        if (current) {
          clusters.push(current);
        }
        current = ch;
      }
    }
    if (current) {
      clusters.push(current);
    }
    return clusters;
  }

  /**
   * Generate Roman Urdu spelling step description for a cluster
   * e.g. "كَ" -> "kaaf zabar ka"
   */
  function describeCluster(cluster) {
    var base = '';
    var marks = [];
    for (var i = 0; i < cluster.length; i++) {
      var ch = cluster[i];
      if (!isCombining(ch) && !base) {
        base = ch;
      } else {
        marks.push(ch);
      }
    }

    var letterName = LETTER_NAMES[base] || base;
    var letterSound = LETTER_SOUNDS[base] || '';

    var harakatNames = [];
    var vowel = '';

    for (var j = 0; j < marks.length; j++) {
      var m = marks[j];
      if (m === '\u064E') { // Zabar
        harakatNames.push('zabar');
        vowel = 'a';
      } else if (m === '\u0650') { // Zer
        harakatNames.push('zer');
        vowel = 'i';
      } else if (m === '\u064F') { // Pesh
        harakatNames.push('pesh');
        vowel = 'u';
      } else if (m === '\u064B') { // Do zabar
        harakatNames.push('do zabar');
        vowel = 'an';
      } else if (m === '\u064D') { // Do zer
        harakatNames.push('do zer');
        vowel = 'in';
      } else if (m === '\u064C') { // Do pesh
        harakatNames.push('do pesh');
        vowel = 'un';
      } else if (m === '\u0670') { // Khada zabar
        harakatNames.push('khada zabar');
        vowel = 'aa';
      } else if (m === '\u0656') { // Khadi zer
        harakatNames.push('khadi zer');
        vowel = 'ee';
      } else if (m === '\u0657') { // Ulta pesh
        harakatNames.push('ulta pesh');
        vowel = 'oo';
      } else if (m === '\u0651') { // Tashdeed
        harakatNames.push('tashdeed');
      } else if (m === '\u0652' || m === '\u06E1') { // Jazm
        harakatNames.push('jazm');
      }
    }

    if (harakatNames.length === 0) {
      return letterName;
    }

    var result = letterName + ' ' + harakatNames.join(' ');
    if (vowel && letterSound) {
      result += ' ' + (base === 'ا' || base === 'ء' ? vowel : letterSound + vowel);
    }
    return result;
  }

  /**
   * Romanize full word for the final step (e.g. "= kataba")
   */
  function romanizeWord(text) {
    var clusters = splitClusters(text);
    var out = '';
    for (var i = 0; i < clusters.length; i++) {
      var c = clusters[i];
      var base = c[0];
      var s = LETTER_SOUNDS[base] || '';
      var hasZabar = c.indexOf('\u064E') !== -1;
      var hasZer = c.indexOf('\u0650') !== -1;
      var hasPesh = c.indexOf('\u064F') !== -1;
      var hasKhadaZ = c.indexOf('\u0670') !== -1;
      var hasKhadiZer = c.indexOf('\u0656') !== -1;
      var hasUltaPesh = c.indexOf('\u0657') !== -1;
      var hasDoZ = c.indexOf('\u064B') !== -1;
      var hasDoZer = c.indexOf('\u064D') !== -1;
      var hasDoP = c.indexOf('\u064C') !== -1;

      if (base === 'ا' || base === 'أ' || base === 'ء') {
        s = '';
      }
      out += s;
      if (hasKhadaZ) out += 'aa';
      else if (hasKhadiZer) out += 'ee';
      else if (hasUltaPesh) out += 'oo';
      else if (hasDoZ) out += 'an';
      else if (hasDoZer) out += 'in';
      else if (hasDoP) out += 'un';
      else if (hasZabar) out += 'a';
      else if (hasZer) out += 'i';
      else if (hasPesh) out += 'u';
    }
    return out || text;
  }

  /**
   * Render word as connected HTML spans for per-letter coloring
   * Note: No spaces between tags to keep Arabic cursive joining in WebView!
   */
  function renderShapedWord(text) {
    var clusters = splitClusters(text);
    if (clusters.length <= 1) {
      return '<span class="L" data-idx="0">' + (clusters[0] || text) + '</span>';
    }
    var html = '';
    for (var i = 0; i < clusters.length; i++) {
      html += '<span class="L" data-idx="' + i + '">' + clusters[i] + '</span>';
    }
    return html;
  }

  /**
   * Generate default parts for an item if detailed timing parts are not yet specified.
   * Total duration is split among steps:
   * For single letter: 1 part
   * For word in Hijje: N parts for letters + 1 part for whole word
   * For word in Rawaan: N parts evenly split
   */
  function generateDefaultParts(text, duration, isHijje) {
    var clusters = splitClusters(text);
    var n = clusters.length;
    var dur = duration > 0 ? duration : 2.0;

    if (n <= 1) {
      var say = clusters.length ? describeCluster(clusters[0]) : text;
      return [{
        letters: [0],
        start: 0,
        end: dur,
        say: say,
        whole: true
      }];
    }

    var parts = [];
    if (isHijje) {
      // Hijje mode: N spelling steps + 1 whole word step
      // Allocate ~70% of duration to the N steps, and 30% to the whole word
      var stepCount = n;
      var letterTotalDur = dur * 0.72;
      var stepDur = letterTotalDur / stepCount;
      var curTime = 0;

      for (var i = 0; i < n; i++) {
        var startT = Math.round(curTime * 100) / 100;
        var endT = Math.round((curTime + stepDur) * 100) / 100;
        parts.push({
          letters: [i],
          start: startT,
          end: endT,
          say: describeCluster(clusters[i])
        });
        curTime += stepDur;
      }

      // Final whole word step
      var allIdx = [];
      for (var k = 0; k < n; k++) allIdx.push(k);
      parts.push({
        letters: allIdx,
        start: Math.round(curTime * 100) / 100,
        end: Math.round(dur * 100) / 100,
        say: '= ' + romanizeWord(text),
        whole: true
      });
    } else {
      // Rawaan mode: fluent reading, evenly highlight letters as audio proceeds
      var rStep = dur / n;
      var rTime = 0;
      for (var j = 0; j < n; j++) {
        parts.push({
          letters: [j],
          start: Math.round(rTime * 100) / 100,
          end: Math.round((rTime + rStep) * 100) / 100,
          say: romanizeWord(text),
          whole: (j === n - 1)
        });
        rTime += rStep;
      }
    }
    return parts;
  }

  window.QaidaArabic = {
    splitClusters: splitClusters,
    describeCluster: describeCluster,
    romanizeWord: romanizeWord,
    renderShapedWord: renderShapedWord,
    generateDefaultParts: generateDefaultParts
  };

})(window);
