# css and js for the three interactive pieces
#   thumb index tabs that flip to a section with a page turn
#   look up bar that maps a typed word to a section
#   guestbook where each signature becomes an entry and a walking letter
# kept out of build.py so the original page code stays readable
# these are plain strings not f-strings so js braces need no doubling

# letter on each thumb tab
# puzzle gets a question mark since connections and contact both start with c
TAB_LETTERS = {
    "background": "B", "experience": "E", "research": "R", "languages": "L",
    "life": "O", "puzzle": "?", "guestbook": "A", "contact": "C",
}

CSS = r"""
/* read by screen readers but not drawn */
.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }

/* thumb index tabs cut into the right edge like a printed dictionary */
.thumbs { display: none; }
@media (min-width: 64rem) {
  .thumbs { display: flex; flex-direction: column; align-items: flex-end; gap: 0.3rem; position: fixed; right: 0; top: 50%; transform: translateY(-50%); z-index: 30; }
}
.thumbs a {
  display: flex; align-items: center; height: 2.35rem; padding: 0 0.7rem 0 0.8rem; gap: 0.55rem;
  background: var(--surface-2); border: 1px solid var(--rule); border-right: 0; border-radius: 999px 0 0 999px;
  color: var(--muted); text-decoration: none; box-shadow: -2px 2px 0 rgba(0, 0, 0, 0.18);
  transition: background-color .2s, color .2s, padding .25s cubic-bezier(.2,.9,.2,1);
}
.thumbs .l { font: 700 1.05rem/1 var(--serif); width: 0.85rem; text-align: center; }
/* the full headword stays collapsed until hover so the tabs stay narrow */
.thumbs .w { font: 600 0.9rem/1 var(--serif); max-width: 0; overflow: hidden; white-space: nowrap; order: -1; transition: max-width .3s cubic-bezier(.2,.9,.2,1); }
.thumbs a:hover, .thumbs a:focus-visible { color: var(--ink); padding-left: 1rem; }
.thumbs a:hover .w, .thumbs a:focus-visible .w { max-width: 11rem; }
.thumbs a.active { background: var(--accent); border-color: var(--accent); color: var(--bg); }
.thumbs a:focus-visible { outline-offset: -3px; }

/* page turn that covers the main column while the page jumps underneath */
.turn {
  position: fixed; inset: 0; z-index: 60; pointer-events: none; visibility: hidden;
  display: grid; place-content: center; text-align: center; gap: 0.6rem;
  background: linear-gradient(90deg, rgba(0, 0, 0, 0.35), transparent 2.5rem) var(--surface);
  clip-path: inset(0 0 0 100%);
}
@media (min-width: 64rem) { .turn { left: var(--side); } }
.turn b { font: 700 clamp(2.4rem, 6vw, 4rem)/1 var(--serif); letter-spacing: -0.02em; color: var(--ink); }
.turn b .dotsep { color: var(--accent); font-weight: 400; }
.turn span { font: italic 400 1.15rem var(--serif); color: var(--muted); }
.turn.in { visibility: visible; animation: turn-in .32s cubic-bezier(.6,0,.3,1) forwards; }
.turn.out { visibility: visible; animation: turn-out .32s cubic-bezier(.6,0,.3,1) forwards; }
@keyframes turn-in { from { clip-path: inset(0 0 0 100%); } to { clip-path: inset(0 0 0 0); } }
@keyframes turn-out { from { clip-path: inset(0 0 0 0); } to { clip-path: inset(0 100% 0 0); } }

/* look up bar styled as another line of the entry */
.lookup { margin: 0.9rem 0 0; }
.lookup label { font: 600 0.75rem var(--sans); letter-spacing: 0.05em; color: var(--ink); margin-right: 0.5rem; }
.lk-field { display: inline-flex; align-items: center; gap: 0.4rem; position: relative; vertical-align: middle; }
.lk-field input {
  width: min(17rem, 62vw); font: italic 400 1rem var(--serif); color: var(--ink); background: transparent;
  border: 0; border-bottom: 1.5px dashed var(--faint); padding: 0.25rem 1.6rem 0.25rem 0.1rem; border-radius: 0;
  transition: border-color .2s;
}
.lk-field input::placeholder { color: var(--faint); }
.lk-field input:focus { outline: none; border-bottom: 1.5px solid var(--accent); }
.lk-field input::-webkit-search-cancel-button { display: none; }
.lk-in { position: relative; display: inline-block; }
.lk-field kbd { position: absolute; right: 0.2rem; top: 50%; transform: translateY(-50%); font: 500 0.7rem var(--sans); color: var(--faint); border: 1px solid var(--rule); border-radius: 4px; padding: 0 0.3rem; }
.lk-field input:focus ~ kbd, .lk-field input:not(:placeholder-shown) ~ kbd { display: none; }
/* no slash hint on touch screens since there is no keyboard shortcut to use */
@media (pointer: coarse) { .lk-field kbd { display: none; } }
.lk-field button { font: 600 0.82rem var(--sans); color: var(--accent); background: var(--accent-soft); border: 1px solid transparent; border-radius: 999px; padding: 0.25rem 0.8rem; }
.lk-field button:hover { border-color: var(--accent); }
.lk-out { margin: 0.35rem 0 0; min-height: 1.6em; font: 400 0.98rem var(--serif); color: var(--muted); }
.lk-out a { font-variant: small-caps; letter-spacing: 0.03em; }
.lk-out button { font: inherit; font-style: italic; color: var(--accent); background: none; border: 0; padding: 0; text-decoration: underline; text-underline-offset: 0.18em; }

/* guestbook */
.gb-intro { margin: 0 0 1.2rem; max-width: 40rem; }
.gb-form { display: grid; gap: 0.9rem 1rem; max-width: 46rem; }
@media (min-width: 40rem) { .gb-form { grid-template-columns: 13rem 1fr auto; align-items: end; } }
.gb-form label { display: grid; gap: 0.25rem; font: 500 0.8rem var(--sans); color: var(--muted); }
.gb-form input {
  font: 400 1.05rem var(--serif); color: var(--ink); background: var(--surface); border: 1px solid var(--rule);
  border-radius: 6px; padding: 0.55rem 0.7rem; width: 100%; transition: border-color .2s;
}
.gb-form input:focus { outline: none; border-color: var(--accent); }
.gb-form button { font: 600 0.95rem var(--sans); color: var(--bg); background: var(--accent); border: 0; border-radius: 999px; padding: 0.6rem 1.3rem; }
.gb-form button:disabled { opacity: 0.55; }
/* hidden from people but still in the dom for form filling bots */
.gb-trap { position: absolute; left: -9999px; width: 1px; height: 1px; overflow: hidden; }
.gb-msg { margin: 0.6rem 0 0; min-height: 1.6em; font: 400 0.95rem var(--sans); color: var(--muted); }
.gb-msg.err { color: var(--accent); }

/* the floor the letters walk on */
.floor { position: relative; height: 8.5rem; margin: 1.6rem 0 0.5rem; border-bottom: 2px solid var(--rule); overflow: hidden; }
.floor .empty { position: absolute; inset: 0; display: grid; place-items: center; font: italic 400 1rem var(--serif); color: var(--faint); }
.critter { position: absolute; bottom: 0; left: 0; width: 3rem; height: 4.6rem; will-change: transform; cursor: default; }
.critter .body { position: absolute; inset: 0; transform-origin: 50% 100%; }
.critter .g { position: absolute; left: 0; right: 0; bottom: 0.9rem; text-align: center; font: 700 3rem/1 var(--serif); color: var(--c); }
.critter .eyes { position: absolute; left: 50%; bottom: 2.05rem; transform: translateX(-50%); display: flex; gap: 0.12rem; }
.critter .eyes i { width: 0.62rem; height: 0.62rem; border-radius: 50%; background: #fff; position: relative; box-shadow: 0 0 0 1px rgba(0,0,0,.25); }
.critter .eyes i::after { content: ""; position: absolute; top: 0.18rem; left: 0.22rem; width: 0.28rem; height: 0.28rem; border-radius: 50%; background: #111; transition: left .2s; }
.critter.left .eyes i::after { left: 0.08rem; }
.critter.right .eyes i::after { left: 0.3rem; }
.critter .legs { position: absolute; left: 50%; bottom: 0; transform: translateX(-50%); display: flex; gap: 0.5rem; }
.critter .legs i { width: 2px; height: 0.95rem; background: var(--c); border-radius: 2px; transform-origin: 50% 0; }
.critter.walking .legs i:first-child { animation: step .5s ease-in-out infinite alternate; }
.critter.walking .legs i:last-child { animation: step .5s ease-in-out infinite alternate-reverse; }
.critter.walking .body { animation: bob .5s ease-in-out infinite alternate; }
@keyframes step { from { transform: rotate(22deg); } to { transform: rotate(-22deg); } }
@keyframes bob { to { transform: translateY(-2px) rotate(-2deg); } }
.critter .tag {
  position: absolute; bottom: 4.8rem; left: 50%; transform: translateX(-50%); white-space: nowrap;
  font: 500 0.78rem var(--sans); color: var(--bg); background: var(--ink); border-radius: 999px; padding: 0.1rem 0.55rem;
  opacity: 0; transition: opacity .15s; pointer-events: none;
}
.critter:hover .tag, .critter.new .tag { opacity: 1; }
.critter.new .body { animation: drop .7s cubic-bezier(.3,1.6,.5,1) both; }
@keyframes drop { from { transform: translateY(-6rem); } }
@media (max-width: 40rem) { .floor { height: 7rem; } .critter { transform-origin: 0 100%; } .critter .g { font-size: 2.5rem; } }

/* the list reads like tiny dictionary entries */
.gb-list { list-style: none; margin: 1rem 0 0; padding: 0; display: grid; gap: 0.1rem 2.5rem; }
@media (min-width: 52rem) { .gb-list { grid-template-columns: 1fr 1fr; } }
.gb-list li { padding: 0.55rem 0; border-bottom: 1px dashed var(--rule); font-size: 1.02rem; line-height: 1.5; }
.gb-list .hw { font-weight: 700; }
.gb-list .pr { color: var(--muted); font: 400 0.9rem var(--sans); margin-left: 0.4rem; }
.gb-list .ps { color: var(--accent); font-style: italic; margin-left: 0.35rem; }
.gb-list .ex { display: block; font-style: italic; color: var(--muted); }
.gb-list .dt { font: 400 0.78rem var(--sans); color: var(--faint); margin-left: 0.4rem; }
.gb-list li.flash { animation: flash 1.6s ease; }
@keyframes flash { 0%, 40% { background: var(--accent-soft); } 100% { background: transparent; } }
.gb-more { margin-top: 0.9rem; font: 600 0.85rem var(--sans); color: var(--accent); background: none; border: 1px solid var(--rule); border-radius: 999px; padding: 0.35rem 1rem; }
.gb-more:hover { border-color: var(--accent); }
"""


def tabs(sections):
    # one tab per section in page order with the hero skipped
    out = []
    for sid, hw, pos in sections[1:]:
        out.append(f'<a href="#{sid}" data-for="{sid}" data-turn><span class="w">{hw}</span><span class="l" aria-hidden="true">{TAB_LETTERS[sid]}</span><span class="sr">{hw.replace("·", "")}</span></a>')
    return "\n".join(out)


JS = r"""
(function () {
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var data = JSON.parse(document.getElementById("site-data").textContent);
  var root = document.documentElement;

  // headwords keyed by section id so the page turn can show where it is going
  var heads = {};
  data.sections.forEach(function (s) { heads[s[0]] = s[1]; });

  function headHTML(hw) {
    // dots in the headword get the accent colour like everywhere else
    var b = document.createElement("b");
    hw.split("·").forEach(function (part, i) {
      if (i) { var d = document.createElement("span"); d.className = "dotsep"; d.textContent = "·"; b.appendChild(d); }
      b.appendChild(document.createTextNode(part));
    });
    return b;
  }

  // ---- page turn ----
  var turn = document.querySelector(".turn"), turning = false;

  function jump(id) {
    var el = document.getElementById(id);
    if (!el) return;
    // smooth scrolling is on for the whole page so it gets switched off for the instant jump
    var prev = root.style.scrollBehavior;
    root.style.scrollBehavior = "auto";
    if (id === "entry") window.scrollTo(0, 0); else el.scrollIntoView();
    root.style.scrollBehavior = prev;
    history.replaceState(null, "", "#" + id);
    // focus moves to the heading so keyboard and screen reader users land in the right place
    var h = el.querySelector("h1, h2");
    if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
  }

  function turnTo(id, note) {
    if (turning) return;
    if (reduce || !turn) { jump(id); return; }
    turning = true;
    turn.textContent = "";
    turn.appendChild(headHTML(heads[id] || ""));
    if (note) { var s = document.createElement("span"); s.textContent = note; turn.appendChild(s); }
    turn.className = "turn in";
    // a reply needs time to be read so the page holds a little longer when there is one
    var hold = note ? 900 : 90;
    setTimeout(function () {
      jump(id);
      setTimeout(function () {
        turn.className = "turn out";
        setTimeout(function () { turn.className = "turn"; turning = false; }, 340);
      }, hold);
    }, 330);
  }

  document.querySelectorAll("[data-turn]").forEach(function (a) {
    a.addEventListener("click", function (e) { e.preventDefault(); turnTo(a.getAttribute("href").slice(1)); });
  });

  // tabs light up with the same scroll tracking the sidebar uses
  var thumbs = Array.prototype.slice.call(document.querySelectorAll(".thumbs a"));
  window.addEventListener("sectionchange", function (e) {
    thumbs.forEach(function (a) { a.classList.toggle("active", a.getAttribute("data-for") === e.detail); });
  });
  // the first event fires before this script runs so the starting tab is read off the top bar
  var start = document.querySelector(".topbar a.active");
  if (start) thumbs.forEach(function (a) { a.classList.toggle("active", a.getAttribute("data-for") === start.getAttribute("data-for")); });

  // ---- look up ----
  // accents dropped and punctuation trimmed so "Tiếng Việt!" and "tieng viet" match
  function norm(s) {
    return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\u0111/g, "d")
      .replace(/[^a-z0-9+ ]+/g, " ").replace(/\s+/g, " ").trim();
  }
  var index = {}, words = [];
  data.lookup.forEach(function (row) {
    row[0].forEach(function (w) { var k = norm(w); index[k] = { to: row[1], say: row[2] }; words.push(k); });
  });
  // longest first so "lee language lab" wins over "language" in a sentence
  words.sort(function (a, b) { return b.length - a.length; });

  function edits(a, b) {
    // plain levenshtein distance which is plenty for a few hundred short words
    var m = a.length, n = b.length, prev = [], cur, i, j;
    for (j = 0; j <= n; j++) prev[j] = j;
    for (i = 1; i <= m; i++) {
      cur = [i];
      for (j = 1; j <= n; j++) cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      prev = cur;
    }
    return prev[n];
  }

  function find(q) {
    if (index[q]) return { hit: index[q], word: q };
    // plurals and simple verb forms like "muffinss" or "climbs"
    var stems = [q.replace(/es$/, ""), q.replace(/s$/, ""), q.replace(/ing$/, "")];
    for (var i = 0; i < stems.length; i++) if (index[stems[i]]) return { hit: index[stems[i]], word: stems[i] };
    // a whole sentence like "do you play volleyball" finds the known word inside it
    var padded = " " + q + " ";
    for (i = 0; i < words.length; i++) if (padded.indexOf(" " + words[i] + " ") > -1) return { hit: index[words[i]], word: words[i] };
    return null;
  }

  function closest(q) {
    var best = null, bestD = 99;
    words.forEach(function (w) {
      var d = edits(q, w);
      if (d < bestD) { bestD = d; best = w; }
    });
    // short words get less slack or everything would match "cat"
    return bestD <= (q.length <= 4 ? 1 : 2) ? best : null;
  }

  var form = document.getElementById("lookup"), input = document.getElementById("lookup-q"), out = document.getElementById("lookup-out");
  var tryWords = ["volleyball", "python", "hire", "muffin", "papers", "french", "puzzle"];

  function wordButton(w) {
    var b = document.createElement("button");
    b.type = "button"; b.textContent = w;
    b.addEventListener("click", function () { input.value = w; run(w); });
    return b;
  }

  function sectionLink(id) {
    var a = document.createElement("a");
    a.href = "#" + id; a.textContent = (heads[id] || id).replace(/·/g, "");
    a.addEventListener("click", function (e) { e.preventDefault(); turnTo(id); });
    return a;
  }

  function run(raw) {
    var q = norm(raw);
    out.textContent = "";
    if (!q) return;
    var r = find(q);
    if (r) {
      if (r.hit.to === "entry") { out.textContent = r.hit.say; return; }
      if (r.hit.say) out.appendChild(document.createTextNode(r.hit.say + " "));
      out.appendChild(document.createTextNode("Found under "));
      out.appendChild(sectionLink(r.hit.to));
      out.appendChild(document.createTextNode("."));
      turnTo(r.hit.to, r.hit.say || "");
      return;
    }
    out.appendChild(document.createTextNode("No entry for \u201C" + raw.trim().slice(0, 40) + "\u201D. "));
    var near = closest(q);
    if (near) {
      out.appendChild(document.createTextNode("Did you mean "));
      out.appendChild(wordButton(near));
      out.appendChild(document.createTextNode("?"));
    } else {
      // three suggestions that are not the same every time
      var pick = tryWords.slice().sort(function () { return Math.random() - 0.5; }).slice(0, 3);
      out.appendChild(document.createTextNode("This dictionary is still being written. Try "));
      pick.forEach(function (w, i) {
        if (i) out.appendChild(document.createTextNode(i === pick.length - 1 ? " or " : ", "));
        out.appendChild(wordButton(w));
      });
      out.appendChild(document.createTextNode("."));
    }
  }

  if (form) {
    form.addEventListener("submit", function (e) { e.preventDefault(); run(input.value); });
    // slash focuses the look up bar like it does on most search sites
    document.addEventListener("keydown", function (e) {
      var t = e.target.tagName;
      if (e.key === "/" && t !== "INPUT" && t !== "TEXTAREA" && !e.metaKey && !e.ctrlKey) { e.preventDefault(); input.focus(); }
    });
  }

  // ---- guestbook ----
  var api = data.api;
  var gbForm = document.getElementById("gb-form"), gbMsg = document.getElementById("gb-msg");
  var floor = document.getElementById("gb-floor"), list = document.getElementById("gb-list"), more = document.getElementById("gb-more");
  if (!gbForm) return;

  var COLOURS = ["var(--accent)", "var(--star)", "#7BD8A6", "#C9A7FF", "#FF8FAB", "#FFD166", "var(--ink)"];
  var POS = ["n.", "proper n.", "n.", "adj.", "v.", "interj."];
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  var SHOWN = 8, MAX_CRITTERS = 40;
  var entries = [], expanded = false;

  // same name always gets the same colour and part of speech
  function hash(s) { var h = 0; for (var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0; return Math.abs(h); }

  // rough syllables split at each vowel group for a pronunciation line
  // only latin letters are split and anything else gets no pronunciation
  function syllables(name) {
    var w = norm(name).replace(/[^a-z ]/g, "");
    if (!w || w.length < 2) return "";
    return w.split(" ").map(function (part) {
      var bits = part.match(/[^aeiouy]*[aeiouy]+(?:[^aeiouy](?![aeiouy]))?|[^aeiouy]+$/g) || [part];
      // a trailing consonant cluster joins the syllable before it
      if (bits.length > 1 && !/[aeiouy]/.test(bits[bits.length - 1])) bits[bits.length - 2] += bits.pop();
      return bits.join("\u00B7");
    }).join(" ");
  }

  function dateOf(ts) { var d = new Date(ts); return MONTHS[d.getMonth()] + " " + d.getFullYear(); }

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }

  // every bit of visitor text goes in through textContent so nothing they type can become markup
  function entryLi(e) {
    var li = el("li"); li.setAttribute("data-id", e.id);
    li.appendChild(el("span", "hw", e.name));
    var pr = syllables(e.name);
    if (pr) li.appendChild(el("span", "pr", "/" + pr + "/"));
    li.appendChild(el("span", "ps", POS[hash(e.name) % POS.length]));
    li.appendChild(el("span", "dt", "attested " + dateOf(e.ts)));
    if (e.note) li.appendChild(el("span", "ex", "\u201C" + e.note + "\u201D"));
    return li;
  }

  function drawList() {
    list.textContent = "";
    (expanded ? entries : entries.slice(0, SHOWN)).forEach(function (e) { list.appendChild(entryLi(e)); });
    more.hidden = entries.length <= SHOWN;
    more.textContent = expanded ? "Show fewer" : "Show all " + entries.length;
  }
  more.addEventListener("click", function () { expanded = !expanded; drawList(); });

  // ---- walking letters ----
  var critters = [], running = false, last = 0, visible = false;

  function makeCritter(e, isNew) {
    var c = el("div", "critter" + (isNew ? " new" : ""));
    c.style.setProperty("--c", COLOURS[hash(e.name) % COLOURS.length]);
    var body = el("div", "body");
    body.appendChild(el("span", "g", Array.from(e.name)[0].toUpperCase()));
    var eyes = el("span", "eyes"); eyes.appendChild(el("i")); eyes.appendChild(el("i")); body.appendChild(eyes);
    var legs = el("span", "legs"); legs.appendChild(el("i")); legs.appendChild(el("i")); body.appendChild(legs);
    c.appendChild(body);
    c.appendChild(el("span", "tag", e.name));
    var W = floor.clientWidth || 600;
    var st = {
      node: c, x: isNew ? W / 2 - 24 : Math.random() * Math.max(1, W - 48),
      v: (Math.random() < 0.5 ? -1 : 1) * (18 + Math.random() * 22), // pixels per second
      rest: isNew ? 2.5 : Math.random() * 2, hover: false
    };
    c.addEventListener("mouseenter", function () { st.hover = true; });
    c.addEventListener("mouseleave", function () { st.hover = false; });
    if (isNew) setTimeout(function () { c.classList.remove("new"); }, 4000);
    place(st);
    return st;
  }

  function place(st) {
    st.node.style.transform = "translateX(" + st.x.toFixed(1) + "px)";
    st.node.classList.toggle("walking", st.rest <= 0 && !st.hover && !reduce);
    st.node.classList.toggle("left", st.v < 0);
    st.node.classList.toggle("right", st.v > 0);
  }

  function step(t) {
    if (!running) return;
    var dt = Math.min(0.05, (t - (last || t)) / 1000); last = t;
    var W = floor.clientWidth;
    critters.forEach(function (st) {
      if (st.hover) { place(st); return; }
      if (st.rest > 0) { st.rest -= dt; place(st); return; }
      st.x += st.v * dt;
      // turn around at the walls
      if (st.x < 0) { st.x = 0; st.v = Math.abs(st.v); }
      if (st.x > W - 48) { st.x = W - 48; st.v = -Math.abs(st.v); }
      // now and then stop for a look around or change direction
      var r = Math.random();
      if (r < dt * 0.25) st.rest = 0.8 + Math.random() * 2.2;
      else if (r < dt * 0.4) st.v = -st.v;
      place(st);
    });
    requestAnimationFrame(step);
  }

  function setRunning(on) {
    if (reduce) return;
    if (on && !running) { running = true; last = 0; requestAnimationFrame(step); }
    if (!on) running = false;
  }

  // the loop only runs while the floor is on screen so the page stays light
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (es) { visible = es[0].isIntersecting; setRunning(visible && critters.length > 0); }).observe(floor);
  }

  function drawFloor() {
    floor.textContent = ""; critters = [];
    if (!entries.length) { floor.appendChild(el("p", "empty", "No attestations yet. Be the first.")); return; }
    // narrow floors get fewer letters so phones do not end up with one solid pile
    var W = floor.clientWidth || 600, few = entries.slice(0, Math.min(MAX_CRITTERS, Math.max(6, Math.floor(W / 34))));
    few.forEach(function (e, i) {
      var st = makeCritter(e, false);
      // letters start spread out along the floor with a little jitter so they never begin in a pile
      // with motion off they just stay there
      var slot = (W - 48) / few.length;
      st.x = Math.max(0, Math.min(W - 48, (i + 0.5) * slot + (reduce ? 0 : (Math.random() - 0.5) * slot * 0.6)));
      if (reduce) st.rest = 1;
      place(st);
      critters.push(st); floor.appendChild(st.node);
    });
    setRunning(visible);
  }

  function say(text, isErr) { gbMsg.textContent = text; gbMsg.classList.toggle("err", !!isErr); }

  function withTimeout(ms) {
    var ctl = "AbortController" in window ? new AbortController() : null;
    if (ctl) setTimeout(function () { ctl.abort(); }, ms);
    return ctl ? ctl.signal : undefined;
  }

  fetch(api + "/entries", { signal: withTimeout(8000) })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (j) { entries = j.entries || []; drawList(); drawFloor(); })
    .catch(function () {
      floor.appendChild(el("p", "empty", "The guestbook didn't load. Everything else still works."));
    });

  try { var mine = localStorage.getItem("gb-signed"); if (mine) say("You signed as " + mine + ". Thanks for stopping by."); } catch (e) {}

  gbForm.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var fd = new FormData(gbForm);
    var btn = gbForm.querySelector("button");
    btn.disabled = true; say("Signing\u2026");
    fetch(api + "/entries", {
      method: "POST", headers: { "Content-Type": "application/json" }, signal: withTimeout(10000),
      body: JSON.stringify({ name: fd.get("name"), note: fd.get("note"), website: fd.get("website") })
    })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
      .then(function (res) {
        if (!res.ok) { say(res.j.error || "That didn't go through. Try again.", true); return; }
        var e = res.j.entry;
        if (!e) { say("Signed. Thanks for stopping by."); return; }
        entries.unshift(e);
        drawList();
        var first = list.querySelector("li"); if (first) first.classList.add("flash");
        if (!critters.length) floor.textContent = "";
        // the new letter drops in at the middle of the floor with its name showing
        var st = makeCritter(e, true);
        critters.push(st); floor.appendChild(st.node); setRunning(visible);
        gbForm.reset();
        try { localStorage.setItem("gb-signed", e.name); } catch (er) {}
        say("Signed. You're the newest entry, and your letter is down there somewhere.");
      })
      .catch(function () { say("That didn't go through. Try again in a minute.", true); })
      .then(function () { btn.disabled = false; });
  });
})();
"""
