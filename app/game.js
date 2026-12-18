/* WikiThing Race: get from a start article to a target using only links.
   Written for Chromium 69 (Car Thing): no optional chaining, no flex gap.

   Controls in race mode
     button 1      open race menu / end the current race
     button 3      light / dark / Night Shift (also in reading mode)
     button 4      jump to the next section heading (also in reading mode)
     knob turn     scroll, or move the highlight in menus and lists
     knob click    choose / start / play again
     back          undo one step (counts as a click), or go back a screen
     tap           links, menu rows and buttons                              */
(function(){
  var G = window.Game = {};
  var PENALTY = 5;                       // seconds per click over par
  var TIERS = [
    { key: "easy",   name: "Easy" },
    { key: "medium", name: "Medium" },
    { key: "hard",   name: "Hard" }
  ];
  var RACE_KEY = "1", SIZE_KEY = "2";    // button 1: race mode, button 2: text size
  var BOARD_KEY = "wikithing.boards", INIT_KEY = "wikithing.initials";
  var LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";

  var state = "off";      // off | menu | card | play | results | boards
  var overlay = null;     // null | quit | initials
  var sel = 0;            // highlighted row in menus and lists
  var tier = null, puz = null, run = null, result = null, boardTab = 0;
  var initials = null;
  var timerId = null, loaded = false;

  var $ = function(id){ return document.getElementById(id); };
  var gEl = $("game"), hud = $("hud"), panel = $("gpanel");

  function now(){ return (window.performance && performance.now) ? performance.now() : Date.now(); }
  function fmt(sec){ return sec.toFixed(2); }
  function clock(sec){
    var m = Math.floor(sec / 60), s = sec - m * 60;
    return m + ":" + (s < 10 ? "0" : "") + s.toFixed(1);
  }
  function T(id){ return (window.WIKI_TITLES && WIKI_TITLES[id]) || ("#" + id); }

  /* ---------- data ---------- */
  function ensureData(cb){
    if (loaded) return cb();
    var need = 0, done = function(){ if (--need <= 0) { loaded = !!(window.WIKI_TITLES && window.WIKI_PUZZLES); cb(); } };
    ["titles", "puzzles"].forEach(function(n){
      if (window["WIKI_" + n.toUpperCase()]) return;
      need++;
      var s = document.createElement("script");
      s.src = "data/" + n + ".js"; s.onload = done; s.onerror = done;
      document.head.appendChild(s);
    });
    if (!need) { loaded = true; cb(); }
  }

  /* ---------- leaderboards ---------- */
  function boards(){
    try { var b = JSON.parse(localStorage.getItem(BOARD_KEY)); if (b) return b; } catch (e) {}
    return { easy: [], medium: [], hard: [] };
  }
  function saveBoards(b){ try { localStorage.setItem(BOARD_KEY, JSON.stringify(b)); } catch (e) {} }
  function rankFor(key, score){
    var list = boards()[key] || [], r = 0;
    while (r < list.length && list[r].score <= score) r++;
    return r < 5 ? r : -1;
  }

  /* ---------- screens ---------- */
  function showOverlay(html){
    gEl.innerHTML = '<div class="gpage">' + html + '</div>';
    gEl.style.display = "block"; gEl.scrollTop = 0;
    bindTaps();
  }
  function bindTaps(){
    var els = gEl.querySelectorAll("[data-act]");
    for (var i = 0; i < els.length; i++) els[i].onclick = onTap;
  }
  function onTap(e){
    var a = this.getAttribute("data-act"), v = this.getAttribute("data-v");
    e.preventDefault();
    if (a === "tier") { sel = +v; chooseMenu(); }
    else if (a === "start") startRace();
    else if (a === "reroll") newPuzzle();
    else if (a === "again") openCard(tier);
    else if (a === "menu") openMenu();
    else if (a === "tab") { boardTab = +v; renderBoards(); }
    else if (a === "quit-yes") endRace();
    else if (a === "quit-no") closePanel();
    else if (a === "up") letter(+v, 1);
    else if (a === "down") letter(+v, -1);
    else if (a === "ok") confirmLetter(true);
  }

  var MENU_ROWS = TIERS.length + 1;
  function openMenu(){
    stopTimer(); hud.style.display = "none"; closePanel();
    state = "menu";
    ensureData(function(){ renderMenu(); });
  }
  function renderMenu(){
    var b = boards();
    var rows = TIERS.map(function(t, i){
      var best = b[t.key] && b[t.key][0];
      return '<tr class="pick' + (sel === i ? ' sel' : '') + '" data-act="tier" data-v="' + i + '">' +
        '<th>' + t.name + '</th><td class="num">' +
        (best ? 'Best ' + fmt(best.score) + ' <span class="who">' + esc(best.i) + '</span>' : '<span class="muted">No scores yet</span>') +
        '</td></tr>';
    }).join("");
    rows += '<tr class="pick' + (sel === TIERS.length ? ' sel' : '') + '" data-act="tier" data-v="' + TIERS.length + '">' +
      '<th>Leaderboards</th><td class="num muted">Top 5 for each difficulty</td></tr>';
    showOverlay(
      '<h1>WikiThing Race</h1>' +
      '<div class="kicker">Race to jump from a starting Wikipedia article to a target article using only internal hyperlinks.</div>' +
      (loaded ? '' : '<p class="warn">Race data not found. Run <i>tools/build_game.py</i> and copy <i>titles.js</i> and <i>puzzles.js</i> into <i>data</i>.</p>') +
      '<table class="wikitable menu">' + rows + '</table>');
  }
  function chooseMenu(){
    if (sel === TIERS.length) { boardTab = 0; state = "boards"; renderBoards(); return; }
    if (!loaded) return toast("Race data not found");
    openCard(TIERS[sel].key);
  }

  function pick(key){
    var list = WIKI_PUZZLES[key] || [];
    if (!list.length) return null;
    var p = list[Math.floor(Math.random() * list.length)];
    return { s: p[0], t: p[1], par: p[2], route: p[3] };
  }
  function tierInfo(key){ for (var i = 0; i < TIERS.length; i++) if (TIERS[i].key === key) return TIERS[i]; }
  function openCard(key){
    tier = key; puz = pick(key); state = "card"; stopTimer(); hud.style.display = "none";
    if (!puz) { toast("No " + key + " puzzles"); return openMenu(); }
    renderCard();
  }
  function newPuzzle(){ puz = pick(tier); renderCard(); setFocus(1); }
  function renderCard(){
    showOverlay(
      '<h1>' + esc(T(puz.s)) + ' to ' + esc(T(puz.t)) + '</h1>' +
      '<div class="kicker">' + tierInfo(tier).name + ' race</div>' +
      '<table class="wikitable stats">' +
        '<tr><th>Start</th><td>' + esc(T(puz.s)) + '</td></tr>' +
        '<tr><th>Target</th><td><b>' + esc(T(puz.t)) + '</b></td></tr>' +
      '</table>' +
      '<p class="help">Tap links to move. Back undoes a step but still counts as a click. Each click over the shortest route adds ' + PENALTY + ' seconds.</p>' +
      '<div class="btns"><a class="btn primary" data-act="start">Start race</a><a class="btn" data-act="reroll">Different puzzle</a><a class="btn" data-act="menu">Menu</a></div>');
    setFocus(0);
  }

  /* ---------- racing ---------- */
  function startRace(){
    setFocus(-1);
    state = "play";
    gEl.style.display = "none";
    run = { start: now(), clicks: 0, path: [{ id: puz.s, t: 0, kind: "start" }], stack: [puz.s], end: null };
    $("hudTarget").textContent = T(puz.t);
    hud.style.display = "block";
    document.body.classList.add("racing");
    tickHud(); timerId = setInterval(tickHud, 100);
    show(puz.s, false);
  }
  function elapsed(){ return ((run.end || now()) - run.start) / 1000; }
  function tickHud(){
    if (!run) return;
    $("hudTime").textContent = clock(elapsed());
    $("hudClicks").textContent = run.clicks + (run.clicks === 1 ? " click" : " clicks");
  }
  function stopTimer(){ if (timerId) { clearInterval(timerId); timerId = null; } document.body.classList.remove("racing"); }

  function go(id){
    if (state !== "play" || busy || run.end) return;
    run.clicks++;
    run.stack.push(id);
    run.path.push({ id: id, t: elapsed(), kind: "link" });
    if (id === puz.t) run.end = now();
    tickHud();
    show(id, false);
  }
  function undo(){
    if (busy || run.end) return;
    if (run.stack.length < 2) return toast("You’re at the start");
    run.stack.pop();
    var prev = run.stack[run.stack.length - 1];
    run.clicks++;
    run.path.push({ id: prev, t: elapsed(), kind: "back" });
    tickHud();
    show(prev, false);
  }
  G.onShown = function(id){
    if (state === "play" && run && run.end && id === puz.t) setTimeout(finish, 350);
  };

  function endRace(){ closePanel(); run = null; openMenu(); }

  function finish(){
    stopTimer(); hud.style.display = "none";
    var time = (run.end - run.start) / 1000;
    var over = Math.max(0, run.clicks - puz.par);
    var seen = {}, distinct = 0;
    run.path.forEach(function(p){ if (!seen[p.id]) { seen[p.id] = 1; distinct++; } });
    result = {
      tier: tier, time: time, clicks: run.clicks, par: puz.par, over: over,
      score: Math.round((time + over * PENALTY) * 100) / 100,
      avg: time / Math.max(1, run.clicks), visited: distinct,
      path: run.path, route: puz.route, s: puz.s, t: puz.t, rank: -1
    };
    state = "results";
    var r = rankFor(tier, result.score);
    renderResults();
    if (r >= 0) { result.rank = r; startInitials(); }
  }

  function renderResults(){
    var R = result, prev = 0;
    var pathRows = R.path.map(function(p, i){
      var split = i ? '+' + (p.t - prev).toFixed(1) : '';
      prev = p.t;
      var name = p.kind === "back" ? '<i>Back to ' + esc(T(p.id)) + '</i>' : esc(T(p.id));
      if (p.id === R.t) name = '<b>' + name + '</b>';
      return '<tr><td class="num muted">' + i + '</td><td>' + name + '</td><td class="num muted">' + split + '</td><td class="num">' + fmt(p.t) + '</td></tr>';
    }).join("");
    var placed = R.rank >= 0 && R.saved
      ? '<p class="notice">You placed <b>#' + (R.rank + 1) + '</b> on the ' + tierInfo(R.tier).name + ' leaderboard.</p>' : '';
    showOverlay(
      '<h1>' + esc(T(R.s)) + ' to ' + esc(T(R.t)) + '</h1>' +
      '<div class="kicker">Race results · ' + tierInfo(R.tier).name + '</div>' + placed +
      '<h2>Race statistics</h2>' +
      '<table class="wikitable stats">' +
        '<tr><th>Score</th><td class="num"><b>' + fmt(R.score) + '</b></td></tr>' +
        '<tr><th>Total time</th><td class="num">' + fmt(R.time) + '</td></tr>' +
        '<tr><th>Total clicks</th><td class="num">' + R.clicks + '</td></tr>' +
        '<tr><th>Shortest possible</th><td class="num">' + R.par + '</td></tr>' +
        '<tr><th>Extra clicks</th><td class="num">' + R.over + (R.over ? ' (+' + (R.over * PENALTY) + ' s)' : '') + '</td></tr>' +
        '<tr><th>Average time per click</th><td class="num">' + R.avg.toFixed(1) + ' s</td></tr>' +
        '<tr><th>Articles visited</th><td class="num">' + R.visited + '</td></tr>' +
      '</table>' +
      '<h2>Your path</h2>' +
      '<table class="wikitable path"><tr><th class="num">#</th><th>Article</th><th class="num">Split</th><th class="num">Time</th></tr>' + pathRows + '</table>' +
      '<h2>Shortest route</h2>' +
      '<p>' + R.route.map(function(id){ return esc(T(id)); }).join(' → ') + '</p>' +
      '<div class="btns"><a class="btn primary" data-act="again">Play again</a><a class="btn" data-act="menu">Menu</a></div>');
    bsel = -1;
  }

  /* ---------- initials (arcade style) ---------- */
  function startInitials(){
    var last = "AAA";
    try { last = localStorage.getItem(INIT_KEY) || "AAA"; } catch (e) {}
    initials = { pos: 0, chars: last.split("") };
    overlay = "initials"; renderInitials();
  }
  function renderInitials(){
    var boxes = initials.chars.map(function(c, i){
      return '<div class="slot' + (i === initials.pos ? ' on' : '') + '">' +
        '<a class="arrow" data-act="up" data-v="' + i + '">▲</a><div class="ch">' + c + '</div>' +
        '<a class="arrow" data-act="down" data-v="' + i + '">▼</a></div>';
    }).join("");
    panel.className = "dialog";
    panel.innerHTML = '<div class="dhead">New high score: #' + (result.rank + 1) + ' on ' + tierInfo(result.tier).name + '</div>' +
      '<div class="dbody"><p>Score <b>' + fmt(result.score) + '</b>. Enter your initials.</p><div class="slots">' + boxes + '</div>' +
      '<p class="help">Turn the knob to change the letter, press to lock it in.</p></div>' +
      '<div class="dfoot"><a class="btn primary" data-act="ok">' + (initials.pos < 2 ? 'Next letter' : 'Save') + '</a></div>';
    panel.style.display = "block";
    var els = panel.querySelectorAll("[data-act]");
    for (var i = 0; i < els.length; i++) els[i].onclick = onTap;
  }
  function letter(pos, dir){
    initials.pos = pos;
    var k = LETTERS.indexOf(initials.chars[pos]);
    initials.chars[pos] = LETTERS[(k + dir + 26) % 26];
    renderInitials();
  }
  function confirmLetter(){
    if (initials.pos < 2) { initials.pos++; return renderInitials(); }
    var name = initials.chars.join("");
    try { localStorage.setItem(INIT_KEY, name); } catch (e) {}
    var b = boards(), list = b[result.tier] || [];
    list.splice(result.rank, 0, { i: name, score: result.score, time: result.time, clicks: result.clicks,
      par: result.par, from: T(result.s), to: T(result.t) });
    b[result.tier] = list.slice(0, 5); saveBoards(b);
    result.saved = true; closePanel(); renderResults();
  }

  /* ---------- leaderboards ---------- */
  function renderBoards(){
    var key = TIERS[boardTab].key, list = boards()[key] || [];
    var tabs = TIERS.map(function(t, i){
      return '<a class="tab' + (i === boardTab ? ' on' : '') + '" data-act="tab" data-v="' + i + '">' + t.name + '</a>';
    }).join("");
    var rows = "";
    for (var r = 0; r < 5; r++) {
      var e = list[r];
      rows += e
        ? '<tr><td class="num">' + (r + 1) + '</td><td><b>' + esc(e.i) + '</b></td><td class="num"><b>' + fmt(e.score) + '</b></td><td class="num">' + fmt(e.time) + '</td><td class="num">' + e.clicks + '/' + e.par + '</td><td>' + esc(e.from) + ' → ' + esc(e.to) + '</td></tr>'
        : '<tr><td class="num">' + (r + 1) + '</td><td class="muted">—</td><td></td><td></td><td></td><td></td></tr>';
    }
    showOverlay(
      '<h1>Leaderboards</h1>' +
      '<div class="tabs">' + tabs + '</div>' +
      '<table class="wikitable board"><tr><th class="num">Rank</th><th>Name</th><th class="num">Score</th><th class="num">Time</th><th class="num">Clicks</th><th>Race</th></tr>' + rows + '</table>' +
      '<p class="help">Score = time + ' + PENALTY + ' s per click over the shortest route. Lower is better. Turn the knob to switch difficulty. Back returns to the menu.</p>');
  }

  function openQuit(){
    overlay = "quit";
    panel.className = "dialog";
    panel.innerHTML = '<div class="dhead">End this race?</div><div class="dbody"><p>It won’t be scored.</p></div>' +
      '<div class="dfoot"><a class="btn" data-act="quit-no">Keep racing</a><a class="btn destructive" data-act="quit-yes">End race</a></div>';
    panel.style.display = "block";
    var els = panel.querySelectorAll("[data-act]");
    for (var i = 0; i < els.length; i++) els[i].onclick = onTap;
    setFocus(0);
  }
  function closePanel(){
    var was = overlay; overlay = null; panel.style.display = "none"; panel.innerHTML = "";
    bsel = -1; if (was === "quit" || was === "initials") setFocus(state === "card" ? 0 : -1);
  }

  /* ---------- knob focus for on-screen buttons ---------- */
  var bsel = -1;                                   // highlighted button, -1 = none
  function buttons(){ return (overlay ? panel : gEl).querySelectorAll(".btn"); }
  function setFocus(i){
    var bs = buttons();
    bsel = Math.max(-1, Math.min(bs.length - 1, i));
    for (var k = 0; k < bs.length; k++) bs[k].classList.toggle("focus", k === bsel);
    if (bsel >= 0 && !overlay) {
      var b = bs[bsel], top = b.offsetTop - 20, bottom = b.offsetTop + b.offsetHeight + 20;
      if (bottom > gEl.scrollTop + gEl.clientHeight) gEl.scrollTop = bottom - gEl.clientHeight;
      if (top < gEl.scrollTop) gEl.scrollTop = top;
    }
  }
  function pressFocused(){ var b = buttons()[bsel]; if (b) { b.click(); return true; } return false; }

  /* ---------- input hooks (called from index.html) ---------- */
  G.active = function(){ return state !== "off"; };

  G.onLink = function(id){
    if (state === "off") return false;
    if (state === "play" && !overlay) go(id);
    return true;
  };

  G.onWheel = function(dir){
    if (state === "off") return false;
    if (overlay === "initials") { letter(initials.pos, dir); return true; }
    if (overlay === "quit") { setFocus(bsel + dir < 0 ? 0 : bsel + dir); return true; }
    if (overlay) return true;
    if (state === "menu") { sel = (sel + dir + MENU_ROWS) % MENU_ROWS; renderMenu(); return true; }
    if (state === "boards") { boardTab = (boardTab + dir + TIERS.length) % TIERS.length; renderBoards(); return true; }
    if (state === "play") return false;              // normal article scrolling
    if (state === "card") {                           // knob moves between the buttons
      var n = buttons().length; setFocus(((bsel + dir) % n + n) % n); return true;
    }
    if (state === "results") {                        // scroll; past the bottom, move into the buttons
      var atEnd = gEl.scrollTop >= gEl.scrollHeight - gEl.clientHeight - 2;
      if (bsel >= 0) { if (bsel + dir < 0) setFocus(-1); else setFocus(bsel + dir); return true; }
      if (dir > 0 && atEnd) { setFocus(0); return true; }
      gEl.scrollTop += dir * 90; return true;
    }
    gEl.scrollTop += dir * 90; return true;
  };

  G.onKey = function(key){
    if (state === "off") {
      if (key === RACE_KEY) { sel = 0; openMenu(); return true; }
      return false;
    }
    if (key === "3") return false;                    // light / dark / Night Shift works everywhere
    if (key === "m" || key === "M") { toast("Search is off in race mode"); return true; }
    var ok = key === "Enter" || key === " ", bk = key === "Escape" || key === "Backspace";
    if (overlay === "quit") {
      if (ok) pressFocused(); else if (key === RACE_KEY) endRace(); else if (bk) closePanel();
      return true;
    }
    if (overlay === "initials") {
      if (ok) confirmLetter();
      else if (bk && initials.pos > 0) { initials.pos--; renderInitials(); }
      return true;
    }
    switch (state) {
      case "menu":
        if (ok) chooseMenu(); else if (bk || key === RACE_KEY) G.exit();
        return true;
      case "card":
        if (ok) { if (!pressFocused()) startRace(); } else if (bk) openMenu(); else if (key === RACE_KEY) G.exit();
        return true;
      case "play":
        if (bk) undo();
        else if (key === RACE_KEY) openQuit();
        else if (ok) toast("Tap a link to move");
        else if (key === SIZE_KEY || key === "4") return false;   // text size and next heading still work
        return true;
      case "results":
        if (ok) { if (!pressFocused()) openCard(tier); } else if (bk || key === RACE_KEY) openMenu();
        return true;
      case "boards":
        if (bk || ok || key === RACE_KEY) openMenu();
        return true;
    }
    return false;
  };

  G.exit = function(){
    stopTimer(); closePanel(); hud.style.display = "none"; gEl.style.display = "none";
    state = "off"; run = null; toast("Back to reading");
  };
})();
