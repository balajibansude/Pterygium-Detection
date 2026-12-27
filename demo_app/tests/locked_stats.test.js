// Run from the repository root:  node --test demo_app/tests/locked_stats.test.js
// Pure-function tests for the locked-test missed-positive statement. Uses only the built-in node:test runner.
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { missedPositiveText, UNAVAILABLE } = require("../frontend/locked_stats.js");

// The values saved in research/results/image_final_comparison.csv for the locked test (ConvNeXt-Tiny).
const LOCKED = { sensitivity: 0.8571428571428571, sensitivity_ci95: "[0.708, 0.967]" };
const COUNTS = { positives: 28, missed: 4 };

test("matching counts give the miss rate and the complemented CI", () => {
  const r = missedPositiveText(LOCKED, COUNTS);
  assert.equal(r.ok, true);
  assert.match(r.text, /missed 4 of 28 pterygium images \(14\.3%; 95% CI 3\.3%–29\.2%\)/);
});

test("disagreeing counts show the neutral unavailable message, not the numbers", () => {
  const r = missedPositiveText(LOCKED, { positives: 28, missed: 6 });
  assert.equal(r.ok, false);
  assert.equal(r.text, UNAVAILABLE);
  assert.doesNotMatch(r.text, /\d/, "the unavailable message must not contain statistics");
});

test("a missing server block gives the unavailable message", () => {
  assert.equal(missedPositiveText(null, COUNTS).text, UNAVAILABLE);
  assert.equal(missedPositiveText(undefined, COUNTS).ok, false);
});

test("a non-numeric sensitivity gives the unavailable message", () => {
  assert.equal(missedPositiveText({ sensitivity: "0.857", sensitivity_ci95: "[0.708, 0.967]" }, COUNTS).ok, false);
  assert.equal(missedPositiveText({ sensitivity: NaN, sensitivity_ci95: "[0.708, 0.967]" }, COUNTS).ok, false);
});

test("invalid counts give the unavailable message", () => {
  const bad = [
    { positives: 0, missed: 0 },
    { positives: 28, missed: 29 },
    { positives: 28, missed: -1 },
    { positives: 28.5, missed: 4 },
    { positives: "28", missed: 4 },
    { positives: 28 },
    null,
  ];
  for (const c of bad) {
    assert.equal(missedPositiveText(LOCKED, c).ok, false, JSON.stringify(c));
  }
});

test("a missing or malformed CI still shows the rate, with the CI stated as unavailable", () => {
  for (const ci of [undefined, "", "not a range", "[0.708]", "[0.9, 0.5]", "[1.2, 1.4]"]) {
    const r = missedPositiveText({ sensitivity: LOCKED.sensitivity, sensitivity_ci95: ci }, COUNTS);
    assert.equal(r.ok, true, `ci=${ci}`);
    assert.match(r.text, /\(14\.3%; 95% CI unavailable\)/, `ci=${ci}`);
  }
});

test("the tolerance accepts rounding in the stored sensitivity but not a real mismatch", () => {
  const rounded = { sensitivity: 0.8571, sensitivity_ci95: "[0.708, 0.967]" };
  assert.equal(missedPositiveText(rounded, COUNTS).ok, true);
  const off = { sensitivity: 0.8, sensitivity_ci95: "[0.708, 0.967]" };
  assert.equal(missedPositiveText(off, COUNTS).ok, false);
});
