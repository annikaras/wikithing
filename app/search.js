/* WikiThing search (5th top button, which sends "m").
   Arcade-style entry, like the initials screen: turn the knob to choose a
   character, press to add it. Results update live, including the character
   you're hovering on. The wheel also holds ⌫ (delete) and ✓ (go to results).
   In results: turn to pick, press to open; turn past the last result onto
   "Keep typing" (or press back) to return to typing.
   Back while typing deletes a character (or closes search when empty).
   Written for Chromium 69: no optional chaining, no flex gap.            */
(function(){
  var S = window.Search = {};
  var DEL = "⌫", DONE = "✓";
  var WHEEL = "ABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789-'&.".split("").concat([DEL, DONE]);
  var A = 0, MAX = 5;
  var el = document.getElementById("search");
  var open = false, text = "", wi = A, mode = "enter", results = [], sel = 0;
  var norm = null;

  function fold(s){
    s = s.toLowerCase();
    if (s.normalize) s = s.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    return s;
  }
  function loadTitles(cb){
    if (window.WIKI_TITLES) return cb();
    var s = document.createElement("script");
    s.src = "data/titles.js"; s.onload = cb; s.onerror = cb;
    document.head.appendChild(s);
  }
  function buildIndex(){
    if (norm || !window.WIKI_TITLES) return;
    norm = new Array(WIKI_TITLES.length);
    for (var i = 0; i < WIKI_TITLES.length; i++) norm[i] = WIKI_TITLES[i] ? fold(WIKI_TITLES[i]) : "";
  }
  /* Exact title, then starts with, then a word starts with, then anywhere;
     shorter titles first within each group. */
  function find(q){
    q = fold(q).replace(/^\s+/, "");
    if (!q || !norm) return [];
    // keep only the MAX shortest titles per group, so one-letter searches stay fast
    var best = [[], [], [], []];
    function add(list, i){
      var n = norm[i].length;
      if (list.length === MAX && n >= norm[list[MAX - 1]].length) return;
      var k = list.length;
      while (k > 0 && norm[list[k - 1]].length > n) k--;
      list.splice(k, 0, i);
      if (list.length > MAX) list.pop();
    }
    for (var i = 0; i < norm.length; i++) {
      var t = norm[i], k = t.indexOf(q);
      if (k < 0) continue;
      add(best[t === q ? 0 : k === 0 ? 1 : /[\s(\-\/]/.test(t.charAt(k - 1)) ? 2 : 3], i);
    }
    var out = [];
    for (var b = 0; b < 4 && out.length < MAX; b++)
      for (var j = 0; j < best[b].length && out.length < MAX; j++) out.push(best[b][j]);
    return out;
  }

  function cur(){ return WHEEL[wi]; }
  function isChar(c){ return c !== DEL && c !== DONE; }
  function preview(){ return mode === "enter" && isChar(cur()) ? text + cur() : text; }
  function label(c){ return c === " " ? "␣" : c; }

  function highlight(title, q){
    var fq = fold(q).replace(/^\s+/, ""), t = fold(title), k = fq ? t.indexOf(fq) : -1;
    if (k < 0 || t.length !== title.length) return esc(title);
    return esc(title.slice(0, k)) + "<b>" + esc(title.slice(k, k + fq.length)) + "</b>" + esc(title.slice(k + fq.length));
  }

  function render(){
    var q = preview(), c = cur();
    var slot = mode === "enter"
      ? '<span class="sslot"><a class="sarrow" data-a="up">▲</a><span class="sch' + (isChar(c) ? '' : ' cmd') + '" data-a="press">' + esc(label(c)) + '</span><a class="sarrow" data-a="down">▼</a></span>'
      : '';
    var field = '<div class="sfield' + (mode === "pick" ? ' done' : '') + '"><span class="stext">' +
      esc(text).replace(/ /g, "&nbsp;") + '</span>' + slot + '</div>';
    var list;
    if (!norm) list = '<li class="smsg">Loading titles…</li>';
    else if (!q) list = '<li class="smsg">Turn the knob to choose a letter, press to add it.</li>';
    else {
      results = find(q);
      if (sel > results.length || (mode !== "pick" && sel >= results.length)) sel = 0;
      list = results.length ? results.map(function(id, i){
        return '<li class="sres' + (mode === "pick" && i === sel ? ' sel' : '') + '" data-id="' + id + '">' + highlight(WIKI_TITLES[id], q) + '</li>';
      }).join("") : '<li class="smsg">No articles found for “' + esc(q) + '”.</li>';
    }
    var foot = mode === "enter"
      ? '<a class="btn" data-a="del">⌫ Delete</a><a class="btn primary" data-a="done">✓ Results</a>'
      : '<a class="btn' + (sel === results.length ? ' focus' : '') + '" data-a="back">Keep typing</a>';
    el.innerHTML = '<div class="shead"><h1 class="sh1">Search</h1>' + field + '</div><ul class="slist">' + list + '</ul><div class="sfoot">' + foot + '</div>';
    var as = el.querySelectorAll("[data-a]");
    for (var i = 0; i < as.length; i++) as[i].onclick = onTap;
    var rs = el.querySelectorAll("[data-id]");
    for (var j = 0; j < rs.length; j++) rs[j].onclick = function(){ go(+this.getAttribute("data-id")); };
  }
  function onTap(e){
    e.preventDefault();
    var a = this.getAttribute("data-a");
    if (a === "up") turn(-1);
    else if (a === "down") turn(1);
    else if (a === "press") press();
    else if (a === "del") { del(); render(); }
    else if (a === "done") toResults();
    else if (a === "back") { mode = "enter"; render(); }
  }

  function turn(dir){ wi = (wi + dir + WHEEL.length) % WHEEL.length; render(); }
  function del(){ text = text.slice(0, -1); }
  function toResults(){
    if (!text) { toast("Add a letter first"); return; }
    results = find(text);
    if (!results.length) { toast("No results"); return; }
    mode = "pick"; sel = 0; render();
  }
  function press(){
    var c = cur();
    if (c === DEL) { del(); render(); }
    else if (c === DONE) toResults();
    else if (text.length < 40) {
      if (c === " " && (!text || / $/.test(text))) return;   // no leading or double spaces
      text += c; wi = A; render();
    }
  }
  function go(id){ S.close(true); show(id, true); }

  S.isOpen = function(){ return open; };
  S.open = function(){
    open = true; text = ""; wi = A; mode = "enter"; sel = 0;
    el.style.display = "block"; render();
    loadTitles(function(){
      if (!window.WIKI_TITLES) { el.querySelector(".slist").innerHTML = '<li class="smsg">Titles not found. Copy data/titles.js to the Car Thing.</li>'; return; }
      setTimeout(function(){ buildIndex(); render(); }, 10);
    });
  };
  S.close = function(quiet){ open = false; el.style.display = "none"; el.innerHTML = ""; if (!quiet) toast("Search closed"); };

  S.onWheel = function(dir){
    // past the last result the highlight moves onto "Keep typing"
    if (mode === "pick") { sel = Math.max(0, Math.min(results.length, sel + dir)); render(); }
    else turn(dir);
    return true;
  };
  S.onKey = function(key){
    var ok = key === "Enter" || key === " ", bk = key === "Escape" || key === "Backspace";
    if (key === "m" || key === "M") { S.close(); return true; }
    if (key === "3") return false;                 // light / dark / Night Shift still works
    if (mode === "pick") {
      if (ok && sel === results.length) { mode = "enter"; render(); }
      else if (ok && results[sel] != null) go(results[sel]);
      else if (bk) { mode = "enter"; render(); }
      return true;
    }
    if (ok) press();
    else if (bk) { if (text) { del(); render(); } else S.close(); }
    return true;
  };
})();
