// Comprehensive Interactive Verification of Phase 1 & Phase 2

window.addEventListener('load', async function() {
  const results = [];

  function assert(condition, message) {
    results.push({ test: message, pass: !!condition });
    if (!condition) {
      console.error('FAIL: ' + message);
    } else {
      console.log('PASS: ' + message);
    }
  }

  try {
    // 1. Initial Screen is Home
    const homeScreen = document.getElementById('screenHome');
    assert(homeScreen.classList.contains('active'), 'Home screen is initially active');

    // 2. 12 Cards rendered
    const cards = document.querySelectorAll('.card');
    assert(cards.length === 12, '12 Home cards are rendered');

    // 3. First card has focus
    assert(QaidaNav.getFocused() !== null, 'Spatial navigation focused initial element');

    // 4. Test arrow navigation
    const initialFocused = QaidaNav.getFocused();
    QaidaNav.moveFocus('right');
    const rightFocused = QaidaNav.getFocused();
    assert(initialFocused !== rightFocused, 'Spatial navigation moved focus on ArrowRight');

    // 5. Open Lesson (Sabaq 3 - Page 11)
    window.openPage(11);
    const lessonScreen = document.getElementById('screenLesson');
    assert(lessonScreen.classList.contains('active'), 'Lesson screen opened on openPage(11)');

    // 6. Title and Mode Toggle
    const lessonTitle = document.getElementById('lessonTitle');
    assert(lessonTitle.textContent.indexOf('3/1') !== -1, 'Lesson title displays Sabaq 3/1');

    const segMode = document.getElementById('segMode');
    assert(segMode.style.display !== 'none', 'Mode toggle (Hijje/Rawaan) is displayed when both modes exist');

    // 7. Check Tiles Rendered
    const tiles = document.querySelectorAll('.tile');
    assert(tiles.length > 20, 'Lesson tiles rendered (' + tiles.length + ' tiles)');

    // 8. Test Loop cycling
    const btnLoop = document.getElementById('btnLoop');
    const initialLoop = QaidaPlayer.getLoopMode();
    assert(initialLoop === 'off', 'Initial loop mode is off');
    btnLoop.click();
    assert(QaidaPlayer.getLoopMode() === 'ek lafz', 'Loop cycles to "ek lafz"');
    btnLoop.click();
    assert(QaidaPlayer.getLoopMode() === 'poora page', 'Loop cycles to "poora page"');
    btnLoop.click();
    assert(QaidaPlayer.getLoopMode() === 'off', 'Loop cycles back to "off"');

    // 9. Test Speed cycling
    const btnSpeed = document.getElementById('btnSpeed');
    assert(QaidaPlayer.getSpeed() === 1.0, 'Initial speed is 1x');
    btnSpeed.click();
    assert(QaidaPlayer.getSpeed() === 1.25, 'Speed cycles to 1.25x');
    btnSpeed.click();
    assert(QaidaPlayer.getSpeed() === 0.75, 'Speed cycles to 0.75x');
    btnSpeed.click();
    assert(QaidaPlayer.getSpeed() === 1.0, 'Speed cycles back to 1x');

    // 10. Test Arabic Cluster Splitting & Roman Spelling
    const clusters = QaidaArabic.splitClusters('كَتَبَ');
    assert(clusters.length === 3, 'كَتَبَ splits into 3 clusters: ' + JSON.stringify(clusters));
    assert(clusters[0] === 'كَ' && clusters[1] === 'تَ' && clusters[2] === 'بَ', 'Cluster letters match');

    const desc0 = QaidaArabic.describeCluster(clusters[0]);
    assert(desc0.indexOf('kaaf') !== -1 && desc0.indexOf('zabar') !== -1, 'Cluster 0 describes as kaaf zabar ka: ' + desc0);

    const romanWord = QaidaArabic.romanizeWord('كَتَبَ');
    assert(romanWord === 'kataba', 'Word romanizes to kataba: ' + romanWord);

    // 11. Test Parts Generation
    const parts = QaidaArabic.generateDefaultParts('كَتَبَ', 3.0, true);
    assert(parts.length === 4, 'Hijje parts count is 4 (3 letters + 1 whole word)');
    assert(parts[3].whole === true, 'Final part has whole: true');
    assert(parts[3].say === '= kataba', 'Final part say is "= kataba"');

    // 12. Test Missing Audio Toast
    const dummyItem = { t: 'غَيْرُ_مَوْجُوْد', a: {} };
    QaidaPlayer.playItem(dummyItem, 'hijje');
    const toast = document.getElementById('toast');
    assert(toast.classList.contains('show'), 'Toast shown for item with missing audio');
    assert(toast.textContent.indexOf('audio jald aa rahi hai') !== -1, 'Toast message matches requirement');

    // 13. Test Back Navigation
    const handled = window.qaidaBack();
    assert(handled === true, 'qaidaBack() returned true when closing lesson');
    assert(homeScreen.classList.contains('active'), 'Returned to home screen after Back');

    const exitHandled = window.qaidaBack();
    assert(exitHandled === false, 'qaidaBack() returned false on Home screen (allowing exit)');

  } catch (err) {
    results.push({ test: 'Unexpected error: ' + err.message, pass: false });
  }

  fetch('/test-results?d=' + encodeURIComponent(JSON.stringify(results)));
});
