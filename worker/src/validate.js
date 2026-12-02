// checks a guestbook submission before anything gets stored
// kept separate from the worker so it can be unit tested with plain node

import {
  RegExpMatcher,
  englishDataset,
  englishRecommendedTransformers,
} from "obscenity";

export const NAME_MAX = 24;
export const NOTE_MAX = 90;

// obscenity handles leetspeak and spacing tricks like f.u.c.k
// which a hand rolled word list would miss
const matcher = new RegExpMatcher({
  ...englishDataset.build(),
  ...englishRecommendedTransformers,
});

// letters from any script so names like Phương or 王 pass
// plus space dot apostrophe and hyphen for names like O'Neil or Mary-Jo
const NAME_OK = /^[\p{L}\p{M}\p{N} .'\u2019-]+$/u;

// the note gets a bit more punctuation but still no angle brackets or slashes
const NOTE_OK = /^[\p{L}\p{M}\p{N} .,!?'\u2019"\u201C\u201D:;()&+-]*$/u;

// anything that looks like a link or a handle is spam more often than not
const LINKISH = /(https?:|www\.|\.(com|net|org|io|dev|ru|xyz|ly|gg|co)\b|@)/i;

// collapse runs of whitespace and normalise accents to one form
// so the same name always compares and counts the same
export function clean(s) {
  return String(s ?? "")
    .normalize("NFC")
    .replace(/[\u0000-\u001F\u007F\u200B-\u200F\u2028-\u202E\u2060-\u206F]/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

// counts code points not utf16 units so emoji or rare characters count as one
function len(s) {
  return [...s].length;
}

// joins letters spaced out one at a time like "f u c k" into one word
// only single letter runs are joined so normal word gaps stay put
function unspace(s) {
  return s.replace(/(?<![\p{L}])\p{L}(?:[\s.\-_*]+\p{L}(?![\p{L}])){2,}/gu, (m) => m.replace(/[\s.\-_*]+/g, ""));
}

function rude(s) {
  return matcher.hasMatch(s) || matcher.hasMatch(unspace(s));
}

// returns either { ok: true, name, note } or { ok: false, error }
// error strings are shown to the visitor as is
export function validate(input) {
  const name = clean(input?.name);
  const note = clean(input?.note);

  if (!name) return { ok: false, error: "Add a name first." };
  if (len(name) > NAME_MAX) return { ok: false, error: `Names top out at ${NAME_MAX} characters.` };
  if (!NAME_OK.test(name) || !/\p{L}/u.test(name)) {
    return { ok: false, error: "Names can use letters, spaces, apostrophes and hyphens." };
  }
  if (len(note) > NOTE_MAX) return { ok: false, error: `Keep the sentence under ${NOTE_MAX} characters.` };
  if (!NOTE_OK.test(note)) return { ok: false, error: "That sentence has characters the dictionary can't print." };
  if (LINKISH.test(name) || LINKISH.test(note)) return { ok: false, error: "No links, please." };

  // checked last so the message for ordinary typos stays specific
  if (rude(name) || rude(note)) {
    return { ok: false, error: "Let's keep it printable." };
  }
  return { ok: true, name, note };
}
