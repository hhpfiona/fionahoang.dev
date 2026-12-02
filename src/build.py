# builds index.html for fionahoang.dev
# one python file instead of a framework since the site is a single static page
# copy lives in content.py and this file holds layout css and js
# run from anywhere with python3 src/build.py and it writes index.html at the repo root

from pathlib import Path

import json

from content import *
import extras


# serif for the dictionary feel and a grotesk for ui text
FONTS = "https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;0,8..60,700;1,8..60,400&family=Schibsted+Grotesk:wght@400;500;600&display=swap"

# gallery photos as file width height alt caption
# width and height stop layout shift while images lazy load
# exif is stripped from every photo before it goes in img
LIFE_D = [
    ("me-zoorun.jpg", 1193, 1600, "Fiona giving a thumbs up at the finish line of the Oasis ZooRun", "My first 10K, at the Toronto Zoo. The animals were not impressed...", ""),
    ("me-keyboard.jpg", 1600, 1200, "Fiona pointing in mock shock at a half-built ergonomic keyboard", "Building a keyboard! I ended up with cat-themed keycaps, plus several blind-box items :)", ""),
    ("me-trees.jpg", 1600, 1200, "Fiona smiling while two friends plant shrubs in a wooded area", "Tree planting with the city (not the big one).", ""),
    ("me-cat.jpg", 1252, 1600, "Fiona laughing with an orange and white cat perched on her shoulders", "The cat chose my shoulders!", ""),
    ("me-hotchoc.jpg", 1200, 1600, "Fiona in a beanie and scarf, sticking her tongue out, holding a hot chocolate topped with toasted marshmallow", "Winter in Toronto, survived one hot chocolate at a time.", ""),
    ("me-vietnam.jpg", 1600, 1200, "Fiona in Vietnam in a helmet, face mask and full sun jacket beside parked scooters", "Dressed for the Vietnamese sun, which is to say, completely.", ""),
]

# baking cards as file caption alt
BAKES_D = [
    ("apple-rose-tart.jpg", "Apple rose tart", "Apple tart with slices arranged in a rose"),
    ("cotton-cheesecake.jpg", "Japanese cotton cheesecake", "Japanese cotton cheesecake dusted with icing sugar and topped with a strawberry"),
    ("chocolate-muffins.jpg", "Chocolate muffins", "Chocolate muffins in paper cases"),
]

# id headword part of speech
# drives the sidebar tree the mobile top bar and scroll tracking
# first entry is the hero so it is skipped in the nav
SECTIONS = [
    ("entry", "Fiona Hoang", "n."),
    ("background", "back·ground", "n."),
    ("experience", "ex·pe·ri·ence", "n."),
    ("research", "re·search", "n."),
    ("languages", "lan·guag·es", "pl. n."),
    ("life", "off the clock", "idiom"),
    ("puzzle", "con·nec·tions", "pl. n."),
    ("guestbook", "at·tes·ta·tions", "pl. n."),
    ("contact", "con·tact", "v."),
]

# raw string so backslashes in css survive untouched
CSS = r"""
:root {
  color-scheme: dark;
  /* denim and tangerine is the default palette */
  --bg: #0C1428; --surface: #111C36; --surface-2: #182544;
  --ink: #EAF0FA; --muted: #A3B0CF; --faint: #7B89AE; --rule: #1F2D50;
  --accent: #FFA64D; --accent-rgb: 255, 166, 77; --bg-rgb: 12, 20, 40; --star: #7FD3FF;
  --accent-soft: rgba(var(--accent-rgb), 0.15); --mark: rgba(var(--accent-rgb), 0.3);
  --serif: "Source Serif 4", Georgia, serif; --sans: "Schibsted Grotesk", system-ui, sans-serif;
  --side: 17.5rem;
}
:root[data-palette="espresso"] {
  --bg: #201815; --surface: #29201A; --surface-2: #332822;
  --ink: #EDE4DC; --muted: #C4B5AA; --faint: #A39385; --rule: #3E3128;
  --accent: #FF8FAB; --accent-rgb: 255, 143, 171; --bg-rgb: 32, 24, 21; --star: #B5E07A;
}
body, .side, .topbar, .marquee, .trans, .boxed, .plate img { transition: background-color .45s ease, border-color .45s ease, color .45s ease; }
* { box-sizing: border-box; }
html { scroll-behavior: smooth; -webkit-text-size-adjust: 100%; }
body { margin: 0; background: var(--bg); color: var(--ink); font: 400 1.125rem/1.7 var(--serif); overflow-x: hidden; }
a { color: var(--accent); text-underline-offset: 0.18em; text-decoration-thickness: 1px; }
a:focus-visible, button:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; border-radius: 3px; }
::selection { background: var(--mark); }

/* custom cursor only on mouse or trackpad never on touch */
.cur-dot, .cur-ring { position: fixed; top: 0; left: 0; pointer-events: none; z-index: 100; opacity: 0; border-radius: 50%; transform: translate3d(-100px, -100px, 0); }
.cur-dot { width: 6px; height: 6px; margin: -3px 0 0 -3px; background: var(--accent); }
.cur-ring {
  width: 34px; height: 34px; margin: -17px 0 0 -17px; border: 1px solid rgba(var(--accent-rgb), 0.55);
  display: grid; place-items: center; font: 600 0.62rem var(--sans); letter-spacing: 0.06em; color: var(--bg);
  transition: width .2s, height .2s, margin .2s, background-color .2s, border-color .2s, opacity .2s;
}
body.cursor-on { cursor: none; }
body.cursor-on a, body.cursor-on button { cursor: none; }
body.cursor-on .cur-dot, body.cursor-on .cur-ring { opacity: 1; }
body.cur-link .cur-ring { width: 54px; height: 54px; margin: -27px 0 0 -27px; background: var(--accent-soft); border-color: var(--accent); }
body.cur-look .cur-ring { width: 26px; height: 26px; margin: -13px 0 0 -13px; border-color: var(--ink); }

/* layout */
.layout { display: block; }
@media (min-width: 64rem) { .layout { display: grid; grid-template-columns: var(--side) 1fr; } }

/* mobile top bar replaces the sidebar on narrow screens */
.topbar { position: sticky; top: 0; z-index: 20; display: flex; align-items: center; gap: 1rem; padding: 0.8rem 16px; background: rgba(var(--bg-rgb), 0.88); backdrop-filter: blur(10px); border-bottom: 1px solid var(--rule); font: 500 0.85rem var(--sans); overflow-x: auto; white-space: nowrap; }
.topbar a { color: var(--muted); text-decoration: none; }
.topbar a.active { color: var(--accent); }
.topbar .mono { color: var(--ink); font-weight: 600; margin-right: 0.25rem; }
@media (min-width: 64rem) { .topbar { display: none; } }

/* sidebar parse tree */
.side { display: none; }
@media (min-width: 64rem) {
  .side { display: flex; flex-direction: column; position: sticky; top: 0; height: 100vh; padding: 2rem 1.5rem 1.5rem 2rem; border-right: 1px solid var(--rule); }
}
.root { display: flex; align-items: center; gap: 0.75rem; text-decoration: none; color: var(--ink); }
.root .mono {
  width: 2.6rem; height: 2.6rem; border-radius: 50%; display: grid; place-items: center;
  font: 600 0.85rem var(--sans); background: var(--ink); color: var(--bg); box-shadow: 0 0 0 4px var(--bg), 0 0 0 5px var(--rule);
}
.root .t { font: 600 0.95rem/1.2 var(--sans); }
.root .t i { display: block; font: italic 400 0.85rem var(--serif); color: var(--muted); }
.treewrap { position: relative; margin: 0.75rem 0 0 1.3rem; }
.tree { position: relative; list-style: none; margin: 0; padding: 0.5rem 0 0; }
.tree::before { content: ""; position: absolute; left: 0; top: 0; bottom: 1.35rem; border-left: 1px dashed var(--faint); }
.treewrap .prog { z-index: 1; position: absolute; left: -0.5px; top: 0; width: 2px; height: 0; background: var(--accent); border-radius: 2px; transition: height .45s cubic-bezier(.3,.7,.2,1); }
.tree li { position: relative; padding: 0.55rem 0 0.55rem 1.9rem; }
.tree li::before { content: ""; position: absolute; left: 0; top: 0; width: 1.2rem; height: 1.42rem; border-left: 1px solid transparent; border-bottom: 1px dashed var(--faint); border-bottom-left-radius: 10px; transition: border-color .3s; }
.tree li.seen::before, .tree li.active::before { border-bottom: 1px solid var(--accent); }
.tree a { display: flex; align-items: baseline; gap: 0.45rem; text-decoration: none; color: var(--muted); transition: color .2s, transform .2s; }
.tree a::before {
  content: ""; position: absolute; left: 1.05rem; top: 1.15rem; width: 0.6rem; height: 0.6rem; border-radius: 50%;
  border: 1.5px solid var(--faint); background: var(--bg); transition: background-color .3s, border-color .3s, box-shadow .3s;
}
.tree .hw { font: 600 1rem var(--serif); }
.tree .pos { font: italic 400 0.82rem var(--serif); color: var(--faint); }
.tree a:hover { color: var(--ink); transform: translateX(3px); }
.tree li.seen a::before { border-color: var(--accent); background: var(--surface-2); }
.tree li.active a { color: var(--ink); }
.tree li.active a::before { border-color: var(--accent); background: var(--accent); box-shadow: 0 0 0 4px var(--accent-soft); }
.tree li.active .pos { color: var(--accent); }
.side .status { margin-top: auto; font: 400 0.8rem/1.5 var(--sans); color: var(--muted); }
.side .status .dot { display: inline-block; width: 7px; height: 7px; border-radius: 50%; background: #7BD8A6; margin-right: 0.45rem; box-shadow: 0 0 0 3px rgba(123, 216, 166, 0.2); }
.side .status a { color: var(--muted); }

/* main column */
main { min-width: 0; }
.wrap { max-width: 78rem; padding: 0 16px; margin: 0 auto; }
@media (min-width: 52rem) { .wrap { padding: 0 3rem; } }
@media (min-width: 90rem) { .wrap { padding: 0 4.5rem; } }

mark { color: #fff !important; background: linear-gradient(transparent 55%, var(--mark) 55%) no-repeat 0 0 / 0% 100%; color: inherit; padding: 0 0.08em; transition: background-size 900ms cubic-bezier(.3,.7,.2,1); }
mark.on { background-size: 100% 100%; }

/* headword hero */
.entry { display: grid; gap: 2.5rem; padding: 4.5rem 0 3.5rem; }
@media (min-width: 52rem) { .entry { grid-template-columns: minmax(0, 1fr) 17rem; gap: 3.5rem; align-items: start; padding-top: 5.5rem; } }
@media (min-width: 80rem) { .entry { grid-template-columns: minmax(0, 1fr) 21rem; gap: 5rem; } }
.hw-big { font: 700 clamp(3.2rem, 8.5vw, 5.8rem)/1 var(--serif); letter-spacing: -0.03em; margin: 0; white-space: nowrap; }
.hw-big .ch { display: inline-block; position: relative; transition: color .15s, transform .25s; }
.hw-big .dotsep { color: var(--accent); font-weight: 400; display: inline-block; }
.hw-big .sp { display: inline-block; width: 0.28em; }
/* glyph inspector shows the capital letter on hover */
.hw-big .ch:hover { color: transparent; -webkit-text-stroke: 1.5px var(--accent); }
.hw-big .ch::after {
  content: ""; position: absolute; left: -0.04em; right: -0.04em; top: 0.12em; bottom: 0.02em;
  border: 1px dashed var(--accent); opacity: 0; transition: opacity .15s; pointer-events: none;
}
.hw-big .ch::before {
  content: attr(data-u); position: absolute; left: 50%; top: -0.55em; transform: translateX(-50%);
  font: 500 0.7rem var(--sans); letter-spacing: 0.04em; color: var(--accent); opacity: 0; transition: opacity .15s; white-space: nowrap;
}
.hw-big .ch:hover::after, .hw-big .ch:hover::before { opacity: 1; }
/* intro where letters close up from wide spacing */
@media (prefers-reduced-motion: no-preference) {
  .js .hw-big .ch, .js .hw-big .dotsep { opacity: 0; transform: translateY(0.35em); margin-right: 0.35em; transition: opacity .6s ease, transform .7s cubic-bezier(.2,.9,.2,1), margin .9s cubic-bezier(.2,.9,.2,1), color .15s; transition-delay: calc(var(--i) * 45ms); }
  .js .hw-big.ready .ch, .js .hw-big.ready .dotsep { opacity: 1; transform: none; margin-right: 0; }
}
.pron { font: 400 1.1rem var(--sans); color: var(--muted); margin: 1.1rem 0 0; display: flex; flex-wrap: wrap; gap: 0.5rem 1.1rem; align-items: center; }
.pron .pos { font: italic 400 1.2rem var(--serif); color: var(--accent); }
.greet { font: 400 0.88rem var(--sans); color: var(--muted); border: 1px solid var(--rule); border-radius: 999px; padding: 0.2rem 0.75rem; background: var(--surface); transition: border-color .2s, color .2s; }
.greet:hover { border-color: var(--accent); color: var(--accent); }
.greet b { color: var(--ink); font-weight: 500; }
.vi { font: italic 400 1.2rem var(--serif); color: var(--ink); margin: 0.4rem 0 0; display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.35rem 1rem; }
.vi .say { font: 400 1rem var(--sans); font-style: normal; color: var(--muted); }
.play { display: inline-flex; align-items: center; gap: 0.35rem; font: 500 0.85rem var(--sans); color: var(--accent); background: var(--accent-soft); border: 1px solid transparent; border-radius: 999px; padding: 0.2rem 0.7rem 0.2rem 0.5rem; transition: border-color .2s; }
.play:hover { border-color: var(--accent); }
.play svg { width: 1.1rem; height: 1.1rem; }
.play.on .w1 { animation: wave 0.9s ease-in-out infinite; }
.play.on .w2 { animation: wave 0.9s ease-in-out 0.2s infinite; }
@keyframes wave { 50% { opacity: 0.25; } }
.vi .say i { font: italic 400 0.95rem var(--serif); color: var(--faint); }
.senses { list-style: none; counter-reset: s; margin: 2rem 0 0; padding: 0; }
.senses li { counter-increment: s; position: relative; padding: 0.55rem 0.75rem 0.55rem 2.6rem; margin: 0 -0.75rem 0.35rem 0; font-size: 1.18rem; line-height: 1.55; border-radius: 8px; transition: background-color .2s; }
.senses li::before { content: counter(s); position: absolute; left: 0.75rem; top: 0.6rem; font: 700 1.15rem var(--serif); color: var(--accent); transition: transform .2s; }
.senses li:hover { background: var(--surface); }
.senses li:hover::before { transform: scale(1.25); }
.senses .lab { font: italic 400 1.05rem var(--serif); color: var(--muted); }
.senses .ex { display: block; font-style: italic; color: var(--muted); font-size: 1.04rem; margin-top: 0.2rem; }
.etym { margin: 1.75rem 0 0; padding-top: 1.2rem; border-top: 1px dashed var(--rule); font-size: 1rem; color: var(--muted); }
.etym b, .see b { font: 600 0.75rem var(--sans); letter-spacing: 0.05em; color: var(--ink); margin-right: 0.5rem; }
.see { margin: 0.5rem 0 0; font-size: 1rem; color: var(--muted); }
.see a { font-variant: small-caps; letter-spacing: 0.03em; }

.plate { margin: 0; }
.plate img { width: 100%; height: auto; display: block; border-radius: 4px; border: 1px solid var(--rule); padding: 0.45rem; background: var(--surface); transition: transform .3s cubic-bezier(.2,.9,.2,1), border-color .3s; }
.plate:hover img { transform: translateY(-4px) rotate(-0.6deg); border-color: var(--accent); }
.plate figcaption { font: 400 0.9rem/1.45 var(--serif); color: var(--muted); margin-top: 0.6rem; transition: color .2s; }
.plate:hover figcaption { color: var(--ink); }
.hero-plate img { aspect-ratio: 4 / 5; object-fit: cover; object-position: 50% 18%; }

/* greetings ticker */
.marquee { border-top: 1px solid var(--rule); border-bottom: 1px solid var(--rule); overflow: hidden; padding: 0.85rem 0; background: var(--surface); }
.track { display: flex; width: max-content; animation: slide 184s linear infinite; }
.marquee:hover .track { animation-play-state: paused; }
.track span { font: italic 400 clamp(1.35rem, 2.6vw, 1.9rem)/1 var(--serif); white-space: nowrap; padding: 0 1.2rem; color: var(--muted); transition: color .2s; }
.track span:hover { color: var(--ink); }
.track span.star { color: var(--star); font-style: normal; padding: 0; }
@keyframes slide { to { transform: translateX(-50%); } }

/* section entries */
section { display: grid; gap: 1.25rem 3rem; padding: 4.5rem 0; border-bottom: 1px solid var(--rule); scroll-margin-top: 3rem; }
@media (min-width: 52rem) { section { grid-template-columns: 14rem minmax(0, 1fr); column-gap: 4rem; } section.wide { grid-template-columns: 1fr; } section.wide .head { position: static; display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.2rem 1rem; } section.wide .head .gloss { margin: 0; flex-basis: 100%; } }
.head { align-self: start; }
@media (min-width: 52rem) { .head { position: sticky; top: 2rem; } }
h2 { display: inline; font: 700 2rem/1.15 var(--serif); letter-spacing: -0.02em; margin: 0; background: linear-gradient(transparent 58%, var(--mark) 58%) no-repeat 0 0 / 0% 100%; transition: background-size .5s cubic-bezier(.3,.7,.2,1); }
.head:hover h2 { background-size: 100% 100%; }
h2 .dotsep { color: var(--accent); font-weight: 400; }
.head .pos { font: italic 400 1.05rem var(--serif); color: var(--accent); display: block; margin-top: 0.3rem; }
.head .gloss { font: 400 0.88rem/1.5 var(--sans); color: var(--muted); margin: 0.75rem 0 0; }
.body { min-width: 0; }
.body > p, .body .prose { max-width: 46rem; }
.body > p { margin: 0 0 1.1rem; }

/* experience */
.defs { list-style: none; margin: 0; padding: 0; counter-reset: d; }
.defs > li { counter-increment: d; position: relative; padding: 1.1rem 1.1rem 1.2rem 3.2rem; margin: 0 0 0.6rem -1.1rem; border-radius: 10px; border: 1px solid transparent; transition: background-color .25s, border-color .25s; }
.defs > li::before { content: counter(d) "."; position: absolute; left: 1.1rem; top: 1.15rem; font: 700 1.2rem var(--serif); color: var(--accent); }
.defs > li:hover { background: var(--surface); border-color: var(--rule); }
.defs h3 { font: 600 1.3rem/1.3 var(--serif); margin: 0; transition: transform .25s, color .25s; }
.defs > li:hover h3 { transform: translateX(4px); color: var(--accent); }
.defs .sub { font: 400 0.9rem var(--sans); color: var(--muted); margin: 0.25rem 0 0.6rem; }
.defs p { margin: 0; }
.tags { display: flex; flex-wrap: wrap; gap: 0.4rem; margin: 0.8rem 0 0; padding: 0; list-style: none; }
.tags li { font: 400 0.76rem var(--sans); color: var(--accent); background: var(--accent-soft); padding: 0.15rem 0.6rem; border-radius: 999px; }

/* research */
.note { font: 400 0.9rem var(--sans); color: var(--muted); margin: 0 0 1.25rem; }
.cites { list-style: none; margin: 0; padding: 0; }
.cites li { border-top: 1px solid var(--rule); }
.cites li:first-child { border-top: 0; }
.cites a { display: grid; grid-template-columns: 1fr auto; gap: 1rem; padding: 1rem 0.25rem; color: var(--ink); text-decoration: none; transition: padding .25s, color .25s; }
.cites a:hover { padding-left: 0.9rem; color: var(--accent); }
.cites .t { font-weight: 600; }
.cites .v { display: block; font: italic 400 1rem var(--serif); color: var(--muted); }
.cites .arr { color: var(--faint); transition: transform .25s, color .25s; }
.cites a:hover .arr { transform: translate(3px, -3px); color: var(--accent); }
.boxed { display: block; margin-top: 2rem; border: 1px solid var(--rule); background: var(--surface); padding: 1.2rem 1.4rem; border-radius: 10px; text-decoration: none; color: var(--ink); transition: border-color .25s, transform .25s; }
.boxed:hover { border-color: var(--accent); transform: translateY(-3px); }
.boxed .k { font: 600 0.75rem var(--sans); letter-spacing: 0.05em; color: var(--star); }
.boxed h3 { font: 600 1.3rem var(--serif); margin: 0.25rem 0 0.3rem; color: var(--accent); }
.boxed p { margin: 0; color: var(--muted); }

/* translations */
.trans { border: 1px solid var(--rule); border-radius: 10px; margin: 0 0 2rem; overflow: hidden; background: var(--surface); }
.trans .t { font: 600 0.78rem var(--sans); letter-spacing: 0.05em; padding: 0.65rem 1rem; border-bottom: 1px solid var(--rule); display: flex; justify-content: space-between; }
.trans .t span { font-weight: 400; color: var(--muted); letter-spacing: 0; }
.trans ul { list-style: none; margin: 0; padding: 0.2rem 1.1rem 0.5rem; }
.trans li { display: grid; grid-template-columns: 7rem minmax(0, 1fr) auto; align-items: baseline; gap: 1rem; padding: 0.6rem 0; border-bottom: 1px dotted var(--rule); }
.trans li:last-child { border-bottom: 0; }
.trans .lang { font: 400 0.88rem var(--sans); color: var(--muted); }
.trans .w { font: 600 1.45rem var(--serif); justify-self: start; transition: transform .2s, color .2s; transform-origin: left center; }
.trans li:hover .w { transform: scale(1.08); color: var(--accent); }
.trans .w[lang="zh"] { font-family: "Songti SC", "Noto Serif SC", "Noto Serif CJK SC", serif; font-weight: 400; }
.trans .lv { font: italic 400 0.95rem var(--serif); color: var(--muted); text-align: right; }
@media (max-width: 30rem) { .trans li { grid-template-columns: 5.5rem minmax(0, 1fr); } .trans .lv { grid-column: 2; text-align: left; margin-top: -0.4rem; } }
.trans li.py .w { font-family: ui-monospace, monospace; font-size: 1rem; font-weight: 400; color: var(--star); }

/* photo gallery as masonry so landscape and portrait shots keep their shape */
.gallery { columns: 2; column-gap: 1.25rem; margin: 0 0 3rem; }
@media (min-width: 60rem) { .gallery { columns: 3; column-gap: 1.5rem; } }
.gallery .plate { break-inside: avoid; margin: 0 0 1.75rem; }
.gallery .plate img { padding: 0; border-radius: 6px; }
.plate figcaption { font-style: italic; }
.usage { display: grid; gap: 1.5rem 2.5rem; padding: 2rem 0 0; border-top: 1px dashed var(--rule); margin-top: 2rem; }
@media (min-width: 60rem) { .usage { grid-template-columns: minmax(0, 2fr) minmax(0, 3fr); align-items: start; } .usage.flip { grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); } }
.usage h3 { font: 700 1.5rem var(--serif); margin: 0; }
.usage .clip video { display: block; max-height: 36rem; width: auto; max-width: 100%; border-radius: 4px; border: 1px solid var(--rule); background: var(--surface); }
.usage .plate + p, .usage p + .plate { margin-top: 1.25rem; }
.usage .tall { max-height: 36rem; width: auto; max-width: 100%; }
.usage h3 .pos { font: italic 400 1rem var(--serif); color: var(--accent); margin-left: 0.4rem; }
.usage p { margin: 0.6rem 0 0; }
.bakes { list-style: none; padding: 0; margin: 2rem 0 0; display: grid; grid-template-columns: repeat(2, 1fr); gap: 1.5rem 1.25rem; }
@media (min-width: 52rem) { .bakes { grid-template-columns: repeat(3, 1fr); } }
.bakes img { width: 100%; height: auto; aspect-ratio: 1; object-fit: cover; display: block; border-radius: 6px; border: 1px solid var(--rule); transition: transform .25s, border-color .25s; }
.bakes li:hover img { transform: scale(1.04); border-color: var(--accent); }
.bakes span { display: block; font: italic 400 0.95rem/1.3 var(--serif); color: var(--muted); margin-top: 0.5rem; }



/* hero link pills */
.hero-links { display: flex; flex-wrap: wrap; gap: 0.5rem; margin: 1.25rem 0 0; }
.pill { font: 600 0.88rem var(--sans); text-decoration: none; color: var(--ink); border: 1.5px solid var(--rule); border-radius: 999px; padding: 0.35rem 0.9rem; transition: border-color .2s, color .2s, transform .2s; }
.pill:hover { border-color: var(--accent); color: var(--accent); transform: translateY(-1px); }
.pill.primary { background: var(--accent); color: var(--bg); border-color: var(--accent); }
.pill.primary:hover { color: var(--bg); }

/* hobby cards stretch their media so paired cards end at the same height */
.hobbies { display: grid; gap: 1.5rem; }
@media (min-width: 60rem) { .hobbies { grid-template-columns: 1fr 1fr; gap: 1.75rem; } }
.hob { background: var(--surface); border: 1px solid var(--rule); border-radius: 12px; padding: 1.4rem 1.4rem 1.2rem; display: flex; flex-direction: column; transition: border-color .25s; }
.hob:hover { border-color: var(--accent); }
.hob h3 { font: 700 1.5rem var(--serif); margin: 0 0 0.5rem; }
.hob h3 .pos { font: italic 400 1rem var(--serif); color: var(--accent); margin-left: 0.4rem; }
.hob p { margin: 0 0 1.1rem; font-size: 1.05rem; line-height: 1.6; }
.hob-media { margin: 0; flex: 1; display: flex; flex-direction: column; }
.hob-media img, .hob-media video { display: block; width: 100%; height: 24rem; flex: 1 0 24rem; object-fit: cover; border-radius: 8px; border: 1px solid var(--rule); background: var(--bg); }
.hob-media.vid video { object-fit: contain; }
.hob-media figcaption { font: italic 400 0.9rem/1.45 var(--serif); color: var(--muted); margin-top: 0.55rem; }
.hob .bakes { grid-template-columns: repeat(3, 1fr); gap: 0.6rem; margin: 1rem 0 0; }
.hob .bakes span { font-size: 0.8rem; }

/* connections puzzle */
.cx { max-width: 40rem; }
.cx-intro { margin: 0 0 1.5rem; }
.cx-solved { display: grid; gap: 0.5rem; margin-bottom: 0.5rem; }
.cx-solved:empty, .cx-solved:has(+ .cx-grid:empty) { margin-bottom: 0; }
.cx-group { min-height: 4.2rem; display: flex; flex-direction: column; justify-content: center; border-radius: 10px; padding: 0.4rem 1rem; text-align: center; color: #1B1A22; animation: cxin .3s ease-out; }
.cx-tile.hop { animation: hop .32s ease-out both; }
@keyframes hop { 40% { transform: translateY(-7px); } 100% { transform: none; } }
.cx-group b { display: block; font: 700 0.95rem var(--sans); letter-spacing: 0.03em; }
.cx-group span { font: 500 0.95rem var(--sans); }
.cx-g0 { background: #FFD36E; } .cx-g1 { background: #A8D672; } .cx-g2 { background: #9CC8FF; } .cx-g3 { background: #D3A6F5; }
@keyframes cxin { from { transform: scale(.98); opacity: 0.2; } to { transform: none; opacity: 1; } }
.cx-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 0.5rem; }
.cx-tile {
  font: 700 clamp(0.72rem, 2.6vw, 0.95rem) var(--sans); letter-spacing: 0.02em; text-transform: uppercase;
  color: var(--ink); background: var(--surface-2); border: 1px solid var(--rule); border-radius: 10px;
  min-height: 4.2rem; padding: 0.4rem; transition: background-color .15s, color .15s, transform .15s; overflow-wrap: anywhere;
}
.cx-tile:hover { transform: translateY(-2px); border-color: var(--accent); }
.cx-tile[aria-pressed="true"] { background: var(--ink); color: var(--bg); border-color: var(--ink); }
.cx-tile.shake { animation: shake .35s; }
@keyframes shake { 25% { transform: translateX(-5px); } 75% { transform: translateX(5px); } }
.cx-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 0.6rem; margin-top: 1rem; }
.cx-bar .mist { font: 400 0.9rem var(--sans); color: var(--muted); margin-right: auto; display: flex; align-items: center; gap: 0.35rem; }
.cx-bar .mist i { width: 0.7rem; height: 0.7rem; border-radius: 50%; background: var(--accent); display: inline-block; }
.cx-btn { font: 600 0.9rem var(--sans); color: var(--ink); background: transparent; border: 1.5px solid var(--rule); border-radius: 999px; padding: 0.45rem 1rem; transition: border-color .2s, background-color .2s; }
.cx-btn:hover:not(:disabled) { border-color: var(--accent); }
.cx-btn.go { background: var(--accent); color: var(--bg); border-color: var(--accent); }
.cx-btn:disabled { opacity: 0.4; }
.cx-board { position: relative; }
.cx-toast {
  position: absolute; left: 50%; top: 50%; transform: translate(-50%, -40%); z-index: 3; pointer-events: none;
  font: 700 0.95rem var(--sans); color: var(--bg); background: var(--ink); padding: 0.5rem 1rem; border-radius: 8px;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35); opacity: 0; transition: opacity .2s, transform .2s;
}
.cx-toast.show { opacity: 1; transform: translate(-50%, -50%); }
.cx-msg { min-height: 1.6em; font: 500 0.95rem var(--sans); color: var(--accent); margin: 0.75rem 0 0; }

/* contact */
.cta { display: inline-block; font: 600 1rem var(--sans); color: var(--bg); background: var(--accent); text-decoration: none; padding: 0.7rem 1.2rem; border-radius: 999px; margin: 0.6rem 0.6rem 0 0; transition: transform .2s, box-shadow .2s; }
.cta:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(var(--accent-rgb), 0.25); }
.cta.alt { background: transparent; color: var(--accent); box-shadow: inset 0 0 0 1.5px var(--accent); }
footer { padding: 1.75rem 0 2.5rem; font: 400 0.85rem var(--sans); color: var(--faint); display: flex; justify-content: space-between; flex-wrap: wrap; gap: 0.5rem; }

/* bold accent treatment */
.marquee { background: var(--accent); border: 0; }
.track span { color: var(--bg) !important; font-weight: 600; }
.track span.star { color: var(--bg) !important; }
.senses li::before, .defs > li::before { color: var(--star); }
.hero-plate img { border-color: var(--accent); box-shadow: 10px 10px 0 var(--accent-soft); }
.root .mono { background: var(--accent); }
h2 { background-size: 100% 100%; }

/* palette switcher */
.palette { display: flex; align-items: center; gap: 0.5rem; margin: 0 0 1.25rem; font: 400 0.78rem var(--sans); color: var(--muted); }
.palette button { display: flex; width: 1.6rem; height: 1.6rem; padding: 0; border-radius: 50%; border: 2px solid var(--rule); overflow: hidden; background: none; transition: transform .2s, border-color .2s; }
.palette button span { flex: 1; }
.palette button:hover { transform: scale(1.1); }
.palette button[aria-pressed="true"] { border-color: var(--ink); }
.side .palette { margin-top: auto; }
.side .status { margin-top: 0 !important; }
.palette-m { margin: 1rem 0 0; }
@media (min-width: 64rem) { .palette-m { display: none; } }

@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  .track { animation: none; }
  *, *::before, *::after { transition: none !important; }
}
"""


# splits the name into one span per letter for the intro animation
# --i staggers each letter and data-u feeds the hover glyph inspector
# the middle dots get their own class so they can fade in separately
def letters(text):
    out, i = [], 0
    for chunk in text.split(" "):
        parts = []
        for ch in chunk:
            if ch == "·":
                parts.append(f'<span class="dotsep" style="--i:{i}" aria-hidden="true">·</span>')
            else:
                parts.append(f'<span class="ch" data-u="{ch.upper()}" style="--i:{i}">{ch}</span>')
            i += 1
        out.append("".join(parts))
    return '<span class="sp"></span>'.join(out)


# fills the page template from content.py and returns the full html
def build():
    tree = "\n".join(f'<li data-for="{sid}"><a href="#{sid}"><span class="hw">{hw}</span><span class="pos">{pos}</span></a></li>' for sid, hw, pos in SECTIONS[1:])
    topbar = "".join(f'<a href="#{sid}" data-for="{sid}">{hw.replace("·", "")}</a>' for sid, hw, pos in SECTIONS[1:])
    defs = "\n".join(f"""
      <li><h3>{e['title']}, {e['org']}</h3><div class="sub">{e['team']}. {e['dates']}</div><p>{e['desc']}</p><ul class="tags">{''.join(f'<li>{t}</li>' for t in e['tags'])}</ul></li>""" for e in EXPERIENCE)
    cites = "\n".join(f"""
      <li><a href="{p['url']}"><span><span class="t">{p['title']}</span><span class="v">{p['venue']}{', ' + p['note'] if p['note'] else ''}.</span></span><span class="arr" aria-hidden="true">↗</span></a></li>""" for p in PAPERS)
    trans = "\n".join(f'<li><span class="lang">{l["name"]}</span><span class="w" lang="{l["code"]}">{l["word"]}</span><span class="lv">{l["level"].lower()}</span></li>' for l in LANGS)
    trans += '<li class="py"><span class="lang">Python</span><span class="w">print("hello")</span><span class="lv">counts, apparently</span></li>'
    plates = "\n".join(f'<figure class="plate" data-cursor="look"><img src="img/{f}" alt="{a}" width="{w}" height="{h}" loading="lazy"><figcaption>{c}</figcaption></figure>' for f, w, h, a, c, pos in LIFE_D)
    bakes = "\n".join(f'<li data-cursor="look"><img src="img/{f}" alt="{a}" width="1000" height="1000" loading="lazy"><span>{c}</span></li>' for f, c, a in BAKES_D)
    greet = ["Hello", "Xin chào", "Bonjour", "Hola", "你好", 'print("hello")']
    # ticker repeats the greetings 8 times so wide screens never show a gap
    track = "".join(f'<span>{g}</span><span class="star" aria-hidden="true">✦</span>' for g in greet) * 8

    # highlighter marks are added here so content.py stays free of markup
    about = ABOUT[:]
    about[2] = about[2].replace("Half of software engineering is arguing about which box something belongs in", "<mark>Half of software engineering is arguing about which box something belongs in</mark>")
    lang_copy = LANG_COPY[:]
    lang_copy[2] = lang_copy[2].replace("Nobody has told me they don't count!", "<mark>Nobody has told me they don't count!</mark>")

    # data the extras script needs goes in as json so the js never has to be templated
    # the replace stops a stray </script> in the copy from ending the block early
    site_data = json.dumps({"sections": SECTIONS, "lookup": LOOKUP, "api": GUESTBOOK_API}, ensure_ascii=False).replace("</", "<\\/")
    thumbs = extras.tabs(SECTIONS)

    body = f"""
<body>
<!-- set the saved palette before first paint so the page never flashes the wrong colours -->
<script>try {{ if (localStorage.getItem("palette") === "espresso") document.documentElement.setAttribute("data-palette", "espresso"); }} catch (e) {{}}</script>
<div class="cur-dot" aria-hidden="true"></div><div class="cur-ring" aria-hidden="true"></div>

<nav class="topbar" aria-label="Sections"><span class="mono">FH</span>{topbar}</nav>
<nav class="thumbs" aria-label="Thumb index">{thumbs}</nav>
<div class="turn" aria-hidden="true"></div>

<div class="layout">
  <aside class="side" aria-label="Page outline">
    <a class="root" href="#entry"><span class="mono">FH</span><span class="t">Fiona Hoang<i>noun</i></span></a>
    <div class="treewrap"><span class="prog" aria-hidden="true"></span><ol class="tree">
      {tree}
    </ol></div>
    <div class="palette" role="group" aria-label="Colour scheme"><span class="lbl">Colours</span><button type="button" data-set="espresso" aria-pressed="false" aria-label="Espresso and strawberry" title="Espresso &amp; strawberry"><span style="background:#201815"></span><span style="background:#FF8FAB"></span></button><button type="button" data-set="denim" aria-pressed="true" aria-label="Denim and tangerine" title="Denim &amp; tangerine"><span style="background:#0C1428"></span><span style="background:#FFA64D"></span></button></div>
    <p class="status"><span class="dot" aria-hidden="true"></span>Open to work<br>Toronto, <time id="clock">--:--</time><br><a href="mailto:{EMAIL}">{EMAIL}</a><br><a href="resume.pdf" target="_blank" rel="noopener">Resume</a> · <a href="{LINKEDIN}">LinkedIn</a> · <a href="{GITHUB}">GitHub</a></p>
  </aside>

  <main>
    <div class="wrap">
      <div class="entry" id="entry">
        <div>
          <h1 class="hw-big" aria-label="Fiona Hoang">{letters("Fi·o·na Hoang")}</h1>
          <p class="pron"><span class="pos">noun</span></p>
          <p class="vi"><span lang="vi">Hoàng Hạnh Phương</span><span class="say">wahng · hahn · fuhng <i>(Southern Vietnamese)</i></span><button type="button" class="play" id="play-name" aria-label="Hear Fiona say her Vietnamese name"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor"/><path class="w1" d="M16 9.5a3.5 3.5 0 0 1 0 5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path class="w2" d="M18.5 7a7 7 0 0 1 0 10" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg><span>Hear it</span></button><audio id="name-audio" preload="none"><source src="audio/name.m4a" type="audio/mp4"><source src="audio/name.mp3" type="audio/mpeg"></audio></p>
          <div class="palette palette-m" role="group" aria-label="Colour scheme"><span class="lbl">Colours</span><button type="button" data-set="espresso" aria-pressed="false" aria-label="Espresso and strawberry" title="Espresso &amp; strawberry"><span style="background:#201815"></span><span style="background:#FF8FAB"></span></button><button type="button" data-set="denim" aria-pressed="true" aria-label="Denim and tangerine" title="Denim &amp; tangerine"><span style="background:#0C1428"></span><span style="background:#FFA64D"></span></button></div>
          <ol class="senses">
            <li>A software engineer. <span class="ex">"She's built AI infrastructure at Huawei and research tools at the University of Toronto, and she's <mark>open to most things, provided they compile</mark>."</span></li>
            <li><span class="lab">(volleyball)</span> A setter: the player who takes the second touch and sets the ball up for a teammate to spike. Makes other people look good; receives none of the credit.</li>
            <li><span class="lab">(informal)</span> A baker, chiefly of cookies and, lately, muffins.</li>
            <li>A speaker of five languages, or six, depending on whether Python counts.</li>
          </ol>
          <p class="etym"><b>ORIGIN</b>From Vietnamese <i lang="vi">Hoàng Hạnh Phương</i>. Published as <i>Phuong Hanh Hoang</i>.</p>
          <p class="see"><b>SEE ALSO</b><a href="#experience">experience</a>, <a href="#research">research</a>, <a href="#languages">languages</a>, <a href="#life">off the clock</a>, <a href="#contact">contact</a></p>
          <form class="lookup" id="lookup" role="search" autocomplete="off"><label for="lookup-q">LOOK UP</label><span class="lk-field"><span class="lk-in"><input id="lookup-q" type="search" name="q" placeholder="volleyball, python, hire…" maxlength="60" spellcheck="false" enterkeyhint="search"><kbd aria-hidden="true">/</kbd></span><button type="submit">Look up</button></span><p class="lk-out" id="lookup-out" role="status" aria-live="polite"></p></form>
          <p class="hero-links"><a class="pill primary" href="resume.pdf" target="_blank" rel="noopener">Resume (PDF)</a><a class="pill" href="{LINKEDIN}">LinkedIn ↗</a><a class="pill" href="{GITHUB}">GitHub ↗</a><a class="pill" href="mailto:{EMAIL}">Email</a></p>
        </div>
        <figure class="plate hero-plate" data-cursor="look">
          <img src="img/headshot.jpg" alt="Fiona Hoang smiling, in a denim jacket" width="733" height="1100">
          <figcaption>Photographed in a rare formal moment.</figcaption>
        </figure>
      </div>
    </div>

    <div class="marquee" aria-label="Hello in five languages, plus Python"><div class="track" aria-hidden="true">{track}</div></div>

    <div class="wrap">
      <section id="background" aria-labelledby="bg-h">
        <div class="head"><h2 id="bg-h">back<span class="dotsep">·</span>ground</h2><span class="pos">noun</span><p class="gloss">The circumstances that explain how someone came to be where they are.</p></div>
        <div class="body">{paras(about)}</div>
      </section>

      <section id="experience" aria-labelledby="exp-h">
        <div class="head"><h2 id="exp-h">ex<span class="dotsep">·</span>pe<span class="dotsep">·</span>ri<span class="dotsep">·</span>ence</h2><span class="pos">noun</span><p class="gloss">Practical knowledge gained by doing the thing, repeatedly, until it works.</p></div>
        <div class="body"><ol class="defs">{defs}
        </ol></div>
      </section>

      <section id="research" aria-labelledby="res-h">
        <div class="head"><h2 id="res-h">re<span class="dotsep">·</span>search</h2><span class="pos">noun</span><p class="gloss">Systematic investigation, followed by a deadline.</p></div>
        <div class="body">
          <p class="note">Published as Phuong Hanh Hoang. The NLP papers are also listed on the <a href="{ACL}">ACL Anthology</a>.</p>
          <ul class="cites">{cites}
          </ul>
          <a class="boxed" href="{PROJECT['url']}"><span class="k">PROJECT, HANDED OFF</span><h3>{PROJECT['name']} ↗</h3><p>{PROJECT['desc']}</p></a>
        </div>
      </section>

      <section id="languages" aria-labelledby="lang-h">
        <div class="head"><h2 id="lang-h">lan<span class="dotsep">·</span>guag<span class="dotsep">·</span>es</h2><span class="pos">plural noun</span><p class="gloss">Systems of communication. How many I speak depends on whether Python counts.</p></div>
        <div class="body">
          <div class="trans"><div class="t">TRANSLATIONS OF "HELLO" <span>level</span></div><ul>{trans}</ul></div>
          {paras(lang_copy)}
        </div>
      </section>

      <section id="life" class="wide" aria-labelledby="life-h">
        <div class="head"><h2 id="life-h">off the clock</h2><span class="pos">idiom</span><p class="gloss">Not working. Observed below in several habitats.</p></div>
        <div class="body">
          <div class="gallery">{plates}</div>
          <div class="hobbies">
            <article class="hob">
              <h3>set<span class="pos">verb</span></h3>
              <p>I play in several volleyball leagues as a setter: the player who takes the second touch and places the ball for a teammate to spike. My job is to make other people look good and get none of the credit, which was excellent preparation for infrastructure work.</p>
              <figure class="hob-media" data-cursor="look"><img src="img/volleyball-set.jpg" alt="Fiona, in a purple jersey, setting the ball at an outdoor tournament" width="1800" height="1221" loading="lazy" style="object-position: 45% 40%"><figcaption>Setting at an outdoor tournament.</figcaption></figure>
            </article>
            <article class="hob">
              <h3>climb<span class="pos">verb</span></h3>
              <p>I boulder indoors and out; in both cases, the only thing separating you from certain death is an old crashpad. It is also the only sport where it is appropriate for one to stare at a wall for hours on end. Most of bouldering is falling off the same move until you stop falling off it, a lot like debugging...</p>
              <figure class="hob-media vid"><video src="video/climb.mp4" poster="video/climb-poster.jpg" width="540" height="888" controls muted playsinline preload="none" aria-label="Video of Fiona climbing an indoor bouldering problem"></video><figcaption>Indoors, on plastic. It's a lot higher (and steeper) than it looks...</figcaption></figure>
            </article>
            <article class="hob">
              <h3>bake<span class="pos">verb</span></h3>
              <p>Cookies are my default, though muffins have been gaining ground. My first birthday cake tasted better than it looked, which I maintain is the correct order of priorities. If you really think about it, recipes are small experiments with fast feedback, and luckily my friends are always happy to be the evaluation set.</p>
              <figure class="hob-media" data-cursor="look"><img src="img/birthday-cake.jpg" alt="A friend, face covered by a cookie sticker, cutting Fiona's first birthday cake" width="1200" height="1600" loading="lazy" style="object-position: 50% 55%"><figcaption>My first birthday cake: Lotus Biscoff sponge, hojicha white chocolate buttercream, and whipped salted maple caramel.</figcaption></figure>
              <ul class="bakes">{bakes}</ul>
            </article>
            <article class="hob">
              <h3>sing<span class="pos">verb</span></h3>
              <p>For a few years I sang alto with <a href="https://www.instagram.com/newresonance/">New Resonance</a>, New College's a cappella group. Favourite small-group pieces: <a href="https://www.youtube.com/watch?v=crWDrNZGaWk">"Hikaru Nara"</a> by Goose house, <a href="https://www.youtube.com/watch?v=_w5t3YP2rwE">"Twelve Dancing Princesses"</a> in the upper voices, and "Burn" from <i>Hamilton</i>, which was never recorded and is therefore, officially, flawless.</p>
              <figure class="hob-media" data-cursor="look"><img src="img/me-rose.jpg" alt="Fiona smiling with a single red rose after a New Resonance performance" width="1251" height="1600" loading="lazy" style="object-position: 50% 30%"><figcaption>After a performance, holding the obligatory rose.</figcaption></figure>
            </article>
          </div>
        </div>
      </section>


      <section id="puzzle" aria-labelledby="puzzle-h">
        <div class="head"><h2 id="puzzle-h">con<span class="dotsep">·</span>nec<span class="dotsep">·</span>tions</h2><span class="pos">plural noun</span><p class="gloss">Things that belong together. Sorting them out is half the fun.</p></div>
        <div class="body cx">
          <p class="cx-intro">I play puzzles when I have a spare minute: Wordle, Connections, sudoku, the Minute Cryptic. So here's a Connections puzzle made out of me. Find the four groups of four. Careful, a few words are trying to mislead you.</p>
          <div class="cx-solved" id="cx-solved"></div>
          <div class="cx-board"><div class="cx-grid" id="cx-grid" role="group" aria-label="Puzzle words"></div><div class="cx-toast" id="cx-toast" aria-hidden="true"></div></div>
          <div class="cx-bar">
            <span class="mist" id="cx-mist" aria-label="Mistakes remaining"></span>
            <button type="button" class="cx-btn" id="cx-shuffle">Shuffle</button>
            <button type="button" class="cx-btn" id="cx-clear" disabled>Deselect all</button>
            <button type="button" class="cx-btn go" id="cx-submit" disabled>Submit</button>
          </div>
          <p class="cx-msg" id="cx-msg" role="status" aria-live="polite"></p>
        </div>
      </section>

      <section id="guestbook" class="wide" aria-labelledby="gb-h">
        <div class="head"><h2 id="gb-h">at<span class="dotsep">·</span>tes<span class="dotsep">·</span>ta<span class="dotsep">·</span>tions</h2><span class="pos">plural noun</span><p class="gloss">Evidence that a word was in use, or that someone was here.</p></div>
        <div class="body">
          <p class="gb-intro">Sign the dictionary. Your name becomes a small entry of its own, and its first letter goes for a walk on the floor below. Everything here is public, so keep it friendly.</p>
          <form class="gb-form" id="gb-form" autocomplete="off">
            <label>Name<input name="name" required maxlength="24" autocomplete="nickname"></label>
            <label>Use Fiona in a sentence (optional)<input name="note" maxlength="90"></label>
            <span class="gb-trap" aria-hidden="true"><label>Website<input name="website" tabindex="-1"></label></span>
            <button type="submit">Sign</button>
          </form>
          <p class="gb-msg" id="gb-msg" role="status" aria-live="polite"></p>
          <div class="floor" id="gb-floor" aria-hidden="true"></div>
          <ol class="gb-list" id="gb-list" aria-label="Signatures"></ol>
          <button type="button" class="gb-more" id="gb-more" hidden></button>
        </div>
      </section>

      <section id="contact" aria-labelledby="contact-h">
        <div class="head"><h2 id="contact-h">con<span class="dotsep">·</span>tact</h2><span class="pos">verb</span><p class="gloss">To get in touch. Usage: highly encouraged.</p></div>
        <div class="body"><p>{CONTACT}</p>
          <a class="cta" href="mailto:{EMAIL}">Email {EMAIL}</a><a class="cta alt" href="resume.pdf" target="_blank" rel="noopener">Resume (PDF)</a><a class="cta alt" href="{LINKEDIN}">LinkedIn ↗</a><a class="cta alt" href="{GITHUB}">GitHub ↗</a></div>
      </section>

      <footer><span>© 2026 Fiona Hoang</span><span>Entry last revised November 2026</span></footer>
    </div>
  </main>
</div>

<script>
document.documentElement.classList.add("js");
(function () {{
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // name intro starts a frame after load so the transition actually runs
  var hw = document.querySelector(".hw-big");
  requestAnimationFrame(function () {{ setTimeout(function () {{ hw.classList.add("ready"); }}, 150); }});

  // highlighter marks sweep in once 80 percent visible
  // reduced motion or old browsers just get them drawn already
  var marks = document.querySelectorAll("mark");
  if (reduce || !("IntersectionObserver" in window)) {{ marks.forEach(function (m) {{ m.classList.add("on"); }}); }}
  else {{
    var mio = new IntersectionObserver(function (es) {{ es.forEach(function (e) {{ if (e.isIntersecting) {{ e.target.classList.add("on"); mio.unobserve(e.target); }} }}); }}, {{ threshold: 0.8 }});
    marks.forEach(function (m) {{ mio.observe(m); }});
  }}

  // palette switcher saves the choice so it sticks between visits
  var btns = document.querySelectorAll(".palette button");
  function applyPalette(name) {{
    if (name === "espresso") document.documentElement.setAttribute("data-palette", "espresso");
    else document.documentElement.removeAttribute("data-palette");
    btns.forEach(function (b) {{ b.setAttribute("aria-pressed", String(b.getAttribute("data-set") === name)); }});
    try {{ localStorage.setItem("palette", name); }} catch (e) {{}}
  }}
  applyPalette(document.documentElement.getAttribute("data-palette") === "espresso" ? "espresso" : "denim");
  btns.forEach(function (b) {{ b.addEventListener("click", function () {{ applyPalette(b.getAttribute("data-set")); }}); }});

  // connections puzzle in the style of the nyt game
  // each tile remembers its group index so checking a guess is just counting
  (function () {{
    var groups = [
      {{ name: "Things I've baked", words: ["SCONE", "CREPE", "MUFFIN", "BROWNIE"] }},
      {{ name: "Choir voice parts", words: ["ALTO", "SOPRANO", "TENOR", "BASS"] }},
      {{ name: "Volleyball terms", words: ["SETTER", "LIBERO", "DIG", "SPIKE"] }},
      {{ name: "Programming languages I use", words: ["PYTHON", "JAVA", "R", "C"] }}
    ];
    var grid = document.getElementById("cx-grid"), solvedEl = document.getElementById("cx-solved");
    var msg = document.getElementById("cx-msg"), mistEl = document.getElementById("cx-mist");
    var submit = document.getElementById("cx-submit"), clear = document.getElementById("cx-clear"), shuffleBtn = document.getElementById("cx-shuffle");
    if (!grid) return;
    var left = [], picked = [], mistakes = 4, done = false, guesses = [], busy = false;
    var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    groups.forEach(function (g, gi) {{ g.words.forEach(function (w) {{ left.push({{ w: w, g: gi }}); }}); }});
    function shuffle(a) {{ for (var i = a.length - 1; i > 0; i--) {{ var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; }} return a; }}
    var toastEl = document.getElementById("cx-toast"), toastTimer = null;
    function toast(text) {{
      toastEl.textContent = text; toastEl.classList.add("show");
      clearTimeout(toastTimer); toastTimer = setTimeout(function () {{ toastEl.classList.remove("show"); }}, 1600);
    }}
    function drawMist() {{
      mistEl.innerHTML = "Mistakes left: ";
      for (var i = 0; i < mistakes; i++) {{ var d = document.createElement("i"); d.setAttribute("aria-hidden", "true"); mistEl.appendChild(d); }}
      mistEl.setAttribute("aria-label", mistakes + " mistakes remaining");
    }}
    function draw() {{
      grid.innerHTML = "";
      left.forEach(function (t) {{
        var b = document.createElement("button");
        b.type = "button"; b.className = "cx-tile"; b.textContent = t.w;
        b.setAttribute("aria-pressed", String(picked.indexOf(t.w) > -1));
        b.disabled = done;
        b.addEventListener("click", function () {{
          var i = picked.indexOf(t.w);
          if (busy) return;
          if (i > -1) picked.splice(i, 1); else if (picked.length < 4) picked.push(t.w);
          msg.textContent = ""; draw();
        }});
        grid.appendChild(b);
      }});
      submit.disabled = done || picked.length !== 4;
      clear.disabled = done || picked.length === 0;
      shuffleBtn.disabled = done;
      drawMist();
    }}
    function reveal(gi) {{
      var g = groups[gi], d = document.createElement("div");
      d.className = "cx-group cx-g" + gi;
      d.innerHTML = "<b></b><span></span>";
      d.querySelector("b").textContent = g.name;
      d.querySelector("span").textContent = g.words.join(", ");
      solvedEl.appendChild(d);
      left = left.filter(function (t) {{ return t.g !== gi; }});
    }}
    submit.addEventListener("click", function () {{
      if (busy) return;
      var key = picked.slice().sort().join("|");
      if (guesses.indexOf(key) > -1) {{ msg.textContent = "Already guessed!"; toast("Already guessed!"); return; }}
      guesses.push(key);
      var counts = {{}};
      picked.forEach(function (w) {{ var g = left.filter(function (t) {{ return t.w === w; }})[0].g; counts[g] = (counts[g] || 0) + 1; }});
      var best = Math.max.apply(null, Object.keys(counts).map(function (k) {{ return counts[k]; }}));
      if (best === 4) {{
        // hop the four tiles then swap them for the coloured row in one frame
        // so the grid never changes height mid animation
        var gi = +Object.keys(counts)[0];
        busy = true; submit.disabled = clear.disabled = shuffleBtn.disabled = true;
        grid.querySelectorAll("[aria-pressed=true]").forEach(function (b, i) {{ b.style.animationDelay = (i * 70) + "ms"; b.classList.add("hop"); }});
        setTimeout(function () {{
          reveal(gi); picked = []; busy = false;
          if (!left.length) done = true;
          msg.textContent = left.length ? "Nice!" : "Solved! You now know me slightly better than most recruiters.";
          draw();
        }}, reduceMotion ? 0 : 560);
        return;
      }} else {{
        mistakes--;
        msg.textContent = best === 3 ? "One away!" : "Not quite.";
        if (best === 3) toast("One away!");
        grid.querySelectorAll("[aria-pressed=true]").forEach(function (b) {{ b.classList.add("shake"); }});
        if (mistakes === 0) {{
          done = true; picked = [];
          msg.textContent = "Out of guesses. Here's how it all fits together.";
          groups.forEach(function (g, gi) {{ if (left.some(function (t) {{ return t.g === gi; }})) reveal(gi); }});
        }}
      }}
      setTimeout(draw, best === 4 || done ? 0 : 380);
    }});
    clear.addEventListener("click", function () {{ picked = []; draw(); }});
    shuffleBtn.addEventListener("click", function () {{ shuffle(left); draw(); }});
    shuffle(left); draw();
  }})();

  // name audio restarts on every click and ignores autoplay rejections
  var pb = document.getElementById("play-name"), au = document.getElementById("name-audio");
  if (pb && au) {{
    pb.addEventListener("click", function () {{ au.currentTime = 0; var pr = au.play(); if (pr && pr.catch) pr.catch(function () {{}}); }});
    au.addEventListener("play", function () {{ pb.classList.add("on"); }});
    au.addEventListener("ended", function () {{ pb.classList.remove("on"); }});
    au.addEventListener("pause", function () {{ pb.classList.remove("on"); }});
  }}

  // toronto clock in the sidebar updated every 20 seconds
  var clock = document.getElementById("clock");
  function tick() {{ try {{ clock.textContent = new Intl.DateTimeFormat("en-CA", {{ hour: "2-digit", minute: "2-digit", hour12: false, timeZone: "America/Toronto" }}).format(new Date()); }} catch (e) {{}} }}
  tick(); setInterval(tick, 20000);

  // parse tree follows scroll
  // a section counts as current once its top passes 35 percent down the viewport
  // the bottom of the page forces contact since it is too short to reach that line
  var ids = {json.dumps([s[0] for s in SECTIONS])};
  var items = Array.prototype.slice.call(document.querySelectorAll(".tree li"));
  var topLinks = Array.prototype.slice.call(document.querySelectorAll(".topbar a"));
  var prog = document.querySelector(".treewrap .prog");
  function setActive(id) {{
    var idx = ids.indexOf(id) - 1;
    items.forEach(function (li, i) {{ li.classList.toggle("active", i === idx); li.classList.toggle("seen", i < idx); }});
    topLinks.forEach(function (a) {{ a.classList.toggle("active", a.getAttribute("data-for") === id); }});
    if (prog) prog.style.height = idx < 0 ? "0px" : (items[idx].offsetTop + 22) + "px";
    // the thumb tabs listen for this instead of tracking scroll a second time
    if (id !== setActive.last) {{ setActive.last = id; window.dispatchEvent(new CustomEvent("sectionchange", {{ detail: id }})); }}
  }}
  function onScroll() {{
    var line = window.innerHeight * 0.35, cur = "entry";
    ids.forEach(function (id) {{ var el = document.getElementById(id); if (el && el.getBoundingClientRect().top <= line) cur = id; }});
    if (window.innerHeight + window.scrollY >= document.body.scrollHeight - 4) cur = "contact";
    setActive(cur);
  }}
  window.addEventListener("scroll", onScroll, {{ passive: true }}); window.addEventListener("resize", onScroll); onScroll();

  // custom cursor with a dot that follows exactly and a ring that eases behind it
  // skipped for touch screens and reduced motion
  if (reduce || !window.matchMedia("(pointer: fine)").matches) return;
  var dot = document.querySelector(".cur-dot"), ring = document.querySelector(".cur-ring");
  var mx = -100, my = -100, rx = -100, ry = -100, on = false;
  document.addEventListener("mousemove", function (e) {{
    mx = e.clientX; my = e.clientY;
    if (!on) {{ on = true; rx = mx; ry = my; document.body.classList.add("cursor-on"); }}
    dot.style.transform = "translate3d(" + mx + "px," + my + "px,0)";
    var t = e.target;
    document.body.classList.toggle("cur-look", !!(t.closest && t.closest("[data-cursor=look]")));
    document.body.classList.toggle("cur-link", !!(t.closest && t.closest("a, button, .tree li, .senses li, .trans li")) && !(t.closest("[data-cursor=look]")));
  }});
  document.addEventListener("mouseleave", function () {{ on = false; document.body.classList.remove("cursor-on"); }});
  (function loop() {{ rx += (mx - rx) * 0.18; ry += (my - ry) * 0.18; ring.style.transform = "translate3d(" + rx + "px," + ry + "px,0)"; requestAnimationFrame(loop); }})();
}})();
</script>
<script id="site-data" type="application/json">{site_data}</script>
<script>{extras.JS}</script>
</body>
</html>
"""
    return HEAD.format(fonts=FONTS, css=CSS + extras.CSS) + body


if __name__ == "__main__":
    # write next to the repo root so github pages serves it as the homepage
    out = Path(__file__).resolve().parent.parent / "index.html"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out}")
