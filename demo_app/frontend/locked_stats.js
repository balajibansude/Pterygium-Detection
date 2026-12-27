"use strict";
/* Pure helper for the locked-test missed-positive statement. It has no DOM access, so tests can run it in Node.
   It never hides the information silently: when the stored counts and the server's sensitivity disagree, or the
   CI cannot be read, it says so in plain words and does not show the inconsistent figures. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.LockedStats = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  const TOLERANCE = 0.0005;
  const UNAVAILABLE =
    "The locked internal test miss rate is not shown, because the stored counts and the sensitivity " +
    "reported by the server do not agree. Neither figure is displayed.";

  /* t: the server's convnext_tiny_locked_test block ({ sensitivity, sensitivity_ci95 }).
     counts: { positives, missed } for the locked test set, from research/results/image_final_comparison.csv.
     Returns { ok, text }. ok is false when the miss rate cannot be shown. */
  function missedPositiveText(t, counts) {
    const positives = counts ? counts.positives : undefined;
    const missed = counts ? counts.missed : undefined;
    const countsValid = Number.isInteger(positives) && Number.isInteger(missed) &&
      positives > 0 && missed >= 0 && missed <= positives;
    if (!t || !countsValid || typeof t.sensitivity !== "number" || !Number.isFinite(t.sensitivity)) {
      return { ok: false, text: UNAVAILABLE };
    }
    const rate = missed / positives;
    if (Math.abs((1 - t.sensitivity) - rate) > TOLERANCE) {
      return { ok: false, text: UNAVAILABLE };
    }
    const base = `In the locked internal test set the model missed ${missed} of ${positives} pterygium images ` +
      `(${(rate * 100).toFixed(1)}%`;
    const tail = "). The interval is wide because the test set is small.";
    const nums = typeof t.sensitivity_ci95 === "string" ? t.sensitivity_ci95.match(/[\d.]+/g) : null;
    if (!nums || nums.length !== 2) {
      return { ok: true, text: `${base}; 95% CI unavailable${tail}` };
    }
    const sLo = Number(nums[0]), sHi = Number(nums[1]);
    if (!(sLo >= 0 && sLo <= sHi && sHi <= 1)) {
      return { ok: true, text: `${base}; 95% CI unavailable${tail}` };
    }
    // The miss-rate CI is the complement of the sensitivity CI (percentile bootstrap, so this is exact).
    const lo = (1 - sHi) * 100, hi = (1 - sLo) * 100;
    return { ok: true, text: `${base}; 95% CI ${lo.toFixed(1)}%–${hi.toFixed(1)}%${tail}` };
  }

  return { missedPositiveText, UNAVAILABLE };
});
