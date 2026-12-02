// unit tests for the submission checks
// run with npm test

import { test } from "node:test";
import assert from "node:assert/strict";
import { validate, clean } from "../src/validate.js";

test("accepts ordinary names from different scripts", () => {
  for (const name of ["Maya", "Mary-Jo O'Neil", "Hoàng Hạnh Phương", "王小明", "José", "Zoë"]) {
    assert.equal(validate({ name }).ok, true, name);
  }
});

test("keeps the note optional", () => {
  const v = validate({ name: "Sam", note: "" });
  assert.equal(v.ok, true);
  assert.equal(v.note, "");
});

test("tidies whitespace and invisible characters", () => {
  assert.equal(clean("  Ana \u200B  Lee  "), "Ana Lee");
  assert.equal(validate({ name: "  Ana   Lee " }).name, "Ana Lee");
});

test("rejects empty or too long names", () => {
  assert.equal(validate({ name: "   " }).ok, false);
  assert.equal(validate({ name: "a".repeat(25) }).ok, false);
  assert.equal(validate({ name: "a".repeat(24) }).ok, true);
});

test("rejects markup and symbols", () => {
  for (const name of ["<script>", "a/b", "1234", "!!!", "hi{}"]) {
    assert.equal(validate({ name }).ok, false, name);
  }
  assert.equal(validate({ name: "Sam", note: "<b>hi</b>" }).ok, false);
});

test("rejects links and handles", () => {
  assert.equal(validate({ name: "Sam", note: "visit www.spam" }).ok, false);
  assert.equal(validate({ name: "Sam", note: "cheap stuff at deals.com now" }).ok, false);
  assert.equal(validate({ name: "Sam", note: "follow me @sam" }).ok, false);
});

test("rejects profanity including disguised spellings", () => {
  for (const name of ["fuck", "f u c k", "s.h.i.t", "fuuuck", "sh1t", "asshole"]) {
    assert.equal(validate({ name }).ok, false, name);
  }
  assert.equal(validate({ name: "Sam", note: "this site is shit" }).ok, false);
});

test("does not flag innocent words that contain rude substrings", () => {
  for (const name of ["Cassandra", "Dickens", "Scunthorpe"]) {
    assert.equal(validate({ name }).ok, true, name);
  }
  assert.equal(validate({ name: "Sam", note: "Fiona sets a mean ball. Classy!" }).ok, true);
  // initials joined by unspace must not trip the filter on their own
  assert.equal(validate({ name: "A J Lee" }).ok, true);
});
