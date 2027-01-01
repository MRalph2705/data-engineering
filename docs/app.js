/* Study timer and reference. No libraries. Data stays in this browser. */
(function () {
  "use strict";
  var BLOCK_SECONDS = 33 * 60 + 33;
  var BREAK_SECONDS = 5 * 60;
  var KEY = "d2ai-study-v1";
  var BLOCKS = [
    ["1. Recall + new", "Recall yesterday from an empty file. Then learn one new step."],
    ["2. Problem", "Solve one problem. Fill the card first."],
    ["3. Look back", "Check the result. Run it again. Write what you reuse."],
    ["4. Blank rebuild (optional)", "Rebuild one old task from an empty file."]
  ];

  function $(id) { return document.getElementById(id); }
  function el(tag, text, cls) {
    var node = document.createElement(tag);
    if (text !== undefined && text !== null) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  }
  function dayKey(date) {
    var d = date || new Date();
    return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  }

  /* ---------- saved state ---------- */
  function fresh() {
    return { days: {}, current: 0, onBreak: false, endAt: null, left: BLOCK_SECONDS, runDay: null, card: {}, next: "", sound: true };
  }
  function tidy(raw) {
    var s = fresh(), name;
    if (raw && typeof raw === "object") for (name in s) if (raw[name] !== undefined) s[name] = raw[name];
    if (!s.days || typeof s.days !== "object") s.days = {};
    if (!s.card || typeof s.card !== "object") s.card = {};
    if (!(s.current >= 0 && s.current < BLOCKS.length)) s.current = 0;
    if (!(s.left >= 0 && s.left <= BLOCK_SECONDS)) s.left = BLOCK_SECONDS;
    return s;
  }
  var state;
  try { state = tidy(JSON.parse(localStorage.getItem(KEY))); } catch (e) { state = fresh(); }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); }
    catch (e) { $("message").textContent = "This browser does not save data. Copy your card before you close."; }
  }
  function doneList(day) {
    if (!Array.isArray(state.days[day])) state.days[day] = [false, false, false, false];
    return state.days[day];
  }
  function count(day) { return Array.isArray(state.days[day]) ? state.days[day].filter(Boolean).length : 0; }

  /* ---------- timer ---------- */
  var lastDay = dayKey(), audio = null;
  function secondsLeft() {
    return state.endAt ? Math.max(0, Math.ceil((state.endAt - Date.now()) / 1000)) : state.left;
  }
  function full() { return state.onBreak ? BREAK_SECONDS : BLOCK_SECONDS; }
  function clockText(s) { return String(Math.floor(s / 60)).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0"); }
  function firstOpen() {
    var list = doneList(dayKey()), i;
    for (i = 0; i < list.length; i++) if (!list[i]) return i;
    return list.length - 1;
  }
  function select(i) {
    state.current = i; state.onBreak = false; state.endAt = null; state.left = BLOCK_SECONDS;
    save(); render();
  }
  function beep() {
    if (!state.sound || !audio) return;
    var osc = audio.createOscillator(), gain = audio.createGain();
    osc.frequency.value = 880; gain.gain.value = 0.15;
    osc.connect(gain); gain.connect(audio.destination);
    osc.start(); osc.stop(audio.currentTime + 0.6);
  }
  function finishBlock(day) {
    doneList(day)[state.current] = true;
    state.endAt = null; state.left = BLOCK_SECONDS; state.onBreak = false;
    if (day === dayKey()) state.current = firstOpen();
    save(); render(); renderHistory();
  }
  function tick() {
    if (dayKey() !== lastDay) {              /* a new day: start again at block 1 */
      lastDay = dayKey();
      if (!state.endAt) { state.current = firstOpen(); state.onBreak = false; state.left = BLOCK_SECONDS; }
      renderHistory(); render();
    }
    if (state.endAt && secondsLeft() === 0) {
      var wasBreak = state.onBreak, day = state.runDay || dayKey();
      beep();
      if (wasBreak) { select(state.current); $("message").textContent = "The break is over."; }
      else { finishBlock(day); $("message").textContent = "Block done."; }
      return;
    }
    $("clock").textContent = clockText(secondsLeft());
    document.title = state.endAt ? clockText(secondsLeft()) + " " + (state.onBreak ? "Break" : "Study") : "Data to AI Engineer: timer and reference";
  }
  function render() {
    var list = doneList(dayKey()), box = $("blocks");
    box.textContent = "";
    BLOCKS.forEach(function (block, i) {
      var li = el("li"), b = el("button", (list[i] ? "\u2713 " : "") + block[0], list[i] ? "finished" : "");
      b.setAttribute("aria-current", String(i === state.current));
      b.addEventListener("click", function () {
        if (state.endAt && !confirm("Stop the timer and change block?")) return;
        select(i);
      });
      li.appendChild(b); box.appendChild(li);
    });
    $("doing").textContent = state.onBreak ? "Break. Stand up." : BLOCKS[state.current][1];
    $("start").textContent = state.endAt ? "Pause" : (secondsLeft() < full() ? "Continue" : "Start");
    tick();
  }
  function renderHistory() {
    var box = $("history"), i, d, n;
    box.textContent = "";
    for (i = 13; i >= 0; i--) {
      d = new Date(); d.setDate(d.getDate() - i);
      n = count(dayKey(d));
      var cell = el("span", String(d.getDate()));
      cell.appendChild(el("b", n ? String(n) : "\u00b7"));
      cell.title = dayKey(d) + ": " + n + " blocks";
      box.appendChild(cell);
    }
    var studied = Object.keys(state.days).filter(function (k) { return count(k) > 0; }).length;
    $("total").textContent = "Days studied: " + studied + ". A missed day needs no catch-up.";
  }

  $("start").addEventListener("click", function () {
    var Ctx = window.AudioContext || window.webkitAudioContext;
    if (!audio && Ctx) audio = new Ctx();
    if (audio && audio.state === "suspended") audio.resume();
    if (state.endAt) { state.left = secondsLeft(); state.endAt = null; }
    else { state.endAt = Date.now() + secondsLeft() * 1000; state.runDay = dayKey(); }
    $("message").textContent = "";
    save(); render();
  });
  $("reset").addEventListener("click", function () { select(state.current); });
  $("break").addEventListener("click", function () {
    if (state.endAt && !state.onBreak && !confirm("Stop this block and take a break?")) return;
    state.onBreak = true; state.left = BREAK_SECONDS; state.endAt = Date.now() + BREAK_SECONDS * 1000;
    save(); render();
  });
  $("done").addEventListener("click", function () { finishBlock(dayKey()); });
  $("sound").checked = state.sound;
  $("sound").addEventListener("change", function () { state.sound = this.checked; save(); });

  /* ---------- card, note, backup ---------- */
  var areas = Array.prototype.slice.call(document.querySelectorAll("[data-card]"));
  function fillText() {
    areas.forEach(function (a) { a.value = state.card[a.dataset.card] || ""; });
    $("next").value = state.next;
    $("sound").checked = state.sound;
  }
  areas.forEach(function (a) { a.addEventListener("input", function () { state.card[a.dataset.card] = a.value; save(); }); });
  $("next").addEventListener("input", function () { state.next = this.value; save(); });

  function copy(text, button) {
    function told(word) {
      var old = button.dataset.label || button.textContent;
      button.dataset.label = old; button.textContent = word;
      setTimeout(function () { button.textContent = old; }, 1500);
    }
    function fallback() {
      var t = el("textarea"); t.value = text; document.body.appendChild(t); t.select();
      var ok = false; try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      t.remove(); told(ok ? "Copied" : "Copy failed");
    }
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(function () { told("Copied"); }, fallback);
    else fallback();
  }
  $("copy-card").addEventListener("click", function () {
    var c = state.card;
    copy("Understand: " + (c.understand || "") + "\nPlan: " + (c.plan || "") +
         "\nCarry out: " + (c.carry || "") + "\nLook back: " + (c.back || ""), this);
  });
  $("clear-card").addEventListener("click", function () {
    if (confirm("Clear the 4 boxes?")) { state.card = {}; save(); fillText(); }
  });
  $("export").addEventListener("click", function () {
    var a = el("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify(state, null, 1)], { type: "application/json" }));
    a.download = "study-backup-" + dayKey() + ".json";
    document.body.appendChild(a); a.click(); a.remove();
  });
  $("import").addEventListener("change", function () {
    var file = this.files[0], input = this;
    if (!file) return;
    file.text().then(function (text) {
      var raw = JSON.parse(text);
      if (!raw || typeof raw.days !== "object") throw new Error("not a backup");
      state = tidy(raw); state.endAt = null;
      save(); fillText(); renderHistory(); render();
      $("message").textContent = "Backup loaded.";
    }).catch(function () { $("message").textContent = "That file is not a study backup."; })
      .then(function () { input.value = ""; });
  });

  /* ---------- reference ---------- */
  var pages = window.REFERENCE || [];
  function linked(text, tag, cls) {
    var node = el(tag, null, cls);
    text.split(/(https?:\/\/[^\s]+)/).forEach(function (part, i) {
      if (i % 2) { var a = el("a", part); a.href = part; a.rel = "noopener"; node.appendChild(a); }
      else if (part) node.appendChild(document.createTextNode(part));
    });
    return node;
  }
  function codeBox(label, code, setup) {
    var box = el("div"), head = el("div", null, "code-head"), buttons = el("span");
    head.appendChild(el("span", label, "muted"));
    var b = el("button", "Copy");
    b.addEventListener("click", function () { copy(code, b); });
    buttons.appendChild(b);
    if (setup) {
      var both = el("button", "Copy with setup");
      both.addEventListener("click", function () { copy(setup + "\n\n" + code, both); });
      buttons.appendChild(document.createTextNode(" "));
      buttons.appendChild(both);
    }
    head.appendChild(buttons); box.appendChild(head); box.appendChild(el("pre", code));
    return box;
  }
  function entryNode(page, entry, showPage) {
    var node = el("section", null, "entry");
    node.appendChild(el("h3", entry.title));
    if (showPage) { var a = el("a", page.title, "muted"); a.href = "#ref/" + page.id; node.appendChild(a); }
    entry.text.forEach(function (line) { node.appendChild(linked(line, "div")); });
    entry.blocks.forEach(function (block) {
      var runnable = block.lang === "python" || block.lang === "tsql";
      node.appendChild(codeBox(block.lang === "text" ? "notes" : block.lang, block.code, runnable ? page.setup : ""));
      if (block.output) { node.appendChild(el("div", "You must see:", "muted")); node.appendChild(el("pre", block.output, "out")); }
      if (block.status) node.appendChild(el("div", block.status, "muted"));
    });
    return node;
  }
  function showPage(id) {
    var page = pages.filter(function (p) { return p.id === id; })[0] || pages[0], box = $("page");
    box.textContent = "";
    if (!page) { box.appendChild(el("p", "reference.js did not load.")); return; }
    box.appendChild(el("h2", page.title));
    if (page.lessons && page.lessons.indexOf("none") !== 0) box.appendChild(el("p", "Lessons: " + page.lessons, "muted"));
    page.intro.forEach(function (line) { box.appendChild(linked(line, "p")); });
    if (page.setup) {
      var d = el("details", null, "entry");
      d.appendChild(el("summary", "Setup: run this first (each example was run after it, in an empty folder)"));
      d.appendChild(codeBox(page.setup_lang, page.setup, ""));
      box.appendChild(d);
    }
    page.entries.forEach(function (entry) { box.appendChild(entryNode(page, entry, false)); });
    Array.prototype.forEach.call(document.querySelectorAll("#toc a"), function (a) {
      a.classList.toggle("on", a.getAttribute("href") === "#ref/" + page.id);
    });
  }
  function search(words) {
    var terms = words.toLowerCase().split(/\s+/).filter(Boolean), box = $("page"), found = 0;
    box.textContent = "";
    var head = el("h2", "Search results");
    box.appendChild(head);
    pages.forEach(function (page) {
      page.entries.forEach(function (entry) {
        var hay = [page.title, entry.title, entry.text.join(" "),
                   entry.blocks.map(function (b) { return b.code; }).join(" ")].join(" ").toLowerCase();
        if (terms.every(function (t) { return hay.indexOf(t) >= 0; })) {
          found++;
          if (found <= 40) box.appendChild(entryNode(page, entry, true));
        }
      });
    });
    head.textContent = found + (found === 1 ? " result" : " results") + (found > 40 ? " (first 40 shown)" : "");
  }
  pages.forEach(function (page) {
    var li = el("li"), a = el("a", page.title);
    a.href = "#ref/" + page.id;
    a.addEventListener("click", function () {
      $("search").value = "";
      if (location.hash === "#ref/" + page.id) showPage(page.id);
    });
    li.appendChild(a); $("toc").appendChild(li);
  });
  $("search").addEventListener("input", function () {
    if (this.value.trim()) search(this.value);
    else showPage((location.hash.split("/")[1]) || "");
  });

  function route() {
    var ref = location.hash.indexOf("#ref") === 0;
    $("view-timer").hidden = ref; $("view-ref").hidden = !ref;
    $("nav-timer").classList.toggle("on", !ref); $("nav-ref").classList.toggle("on", ref);
    if (ref) { $("search").value = ""; showPage(location.hash.split("/")[1] || ""); window.scrollTo(0, 0); }
  }
  window.addEventListener("hashchange", route);

  if (!state.endAt && !state.onBreak && state.left === BLOCK_SECONDS) state.current = firstOpen();
  fillText(); renderHistory(); render(); route();
  setInterval(tick, 500);
})();
