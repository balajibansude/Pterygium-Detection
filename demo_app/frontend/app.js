"use strict";

const $ = (id) => document.getElementById(id);
const fmt3 = (x) => Number(x).toFixed(3);
const fmt2 = (x) => Number(x).toFixed(2);
const STEPS = ["Image quality", "Preprocessing", "Deep learning detection", "Explainability", "Report generation"];
// Locked internal test, ConvNeXt-Tiny: tp 24, fn 4 (28 pterygium images), from research/results/image_final_comparison.csv.
// The API exposes sensitivity but not the counts; missedPositiveSentence() checks these against the API's sensitivity.
const LOCKED_POSITIVES = 28;
const LOCKED_MISSED = 4;

let INFO = null;
let currentFile = null;
let previewUrl = null;

/* ---------- model / research info (read from the verified result files by the server) ---------- */
async function loadInfo() {
  try {
    const r = await fetch("/api/info");
    INFO = await r.json();
  } catch (e) {
    return;
  }
  const m = INFO.model, rs = INFO.research;
  $("max-mb").textContent = INFO.limits.max_upload_mb;
  const t = rs.convnext_tiny_locked_test, s = rs.seed_stability;
  const perf = `Development (cross-validation, ${s.n_seeds} seeds): ROC-AUC ${fmt3(s.auc_mean)} ± ${fmt3(s.auc_sd)}. ` +
    `Locked internal test (n = ${t.n}, evaluated once): ROC-AUC ${fmt3(t.roc_auc)} ${t.roc_auc_ci95}, ` +
    `sensitivity ${fmt3(t.sensitivity)} ${t.sensitivity_ci95}, specificity ${fmt3(t.specificity)} ${t.specificity_ci95}, ` +
    `at threshold ${fmt3(m.threshold)}. Internal validation only on one public dataset; on the same test set, ` +
    `DenseNet121 was not distinguishable (ROC-AUC ${fmt3(rs.densenet121_locked_test.roc_auc)}).`;
  $("r-perf").textContent = perf;
  $("dl-detail").textContent = `${m.name}, initialised from ${m.init} and fine-tuned; ${m.ensemble}. ` + perf;
  const tm = rs.tabular_strict.models;
  const ord = tm.ordinal_logistic_proportional_odds, rf = tm.random_forest, maj = tm.majority_baseline;
  $("tab-perf").textContent =
    `in patient-grouped cross-validation (${rs.tabular_strict.n_eyes} eyes, ${rs.tabular_strict.n_patients} patients), ` +
    `macro-F1 was about ${fmt2(ord.macro_f1_mean)} (ordinal logistic) and ${fmt2(rf.macro_f1_mean)} (random forest), against ` +
    `${fmt2(maj.macro_f1_mean)} for always predicting the most common grade. No model exceeded that baseline's accuracy ` +
    `(${fmt2(maj.accuracy_mean)}).`;
  $("r-model").textContent = `${m.name} (${m.ensemble}; threshold ${m.threshold}, ${m.threshold_rule}; ` +
    `selected by the predefined rule "${m.selection_rule}"; protocol frozen ${m.protocol_frozen_utc})`;
  $("r-prep").textContent = INFO.preprocessing.join(" → ");
  $("footer-model").textContent = `Model: ${m.name} · 5-fold ensemble · threshold ${m.threshold} (frozen ${m.protocol_frozen_utc})`;
}

/* ---------- upload ---------- */
function setFile(file) {
  if (!file) return;
  if (!/^image\/(jpeg|png|webp|bmp)$/.test(file.type)) {
    $("upload-error").textContent = "Please choose a JPEG, PNG, WEBP or BMP image.";
    $("upload-error").hidden = false;
    return;
  }
  // same limit the server enforces (20 MB), checked before the upload is sent
  const maxMb = INFO ? INFO.limits.max_upload_mb : 20;
  if (file.size > maxMb * 1024 * 1024) {
    $("upload-error").textContent = `This file is larger than ${maxMb} MB. Please choose a smaller image.`;
    $("upload-error").hidden = false;
    return;
  }
  $("upload-error").hidden = true;
  hideError();
  currentFile = file;
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  previewUrl = URL.createObjectURL(file);
  $("preview-img").src = previewUrl;
  // the file name is deliberately not shown: it may contain patient identifiers
  $("preview-info").textContent = `${file.type.replace("image/", "").toUpperCase()} · ${file.size < 1024 ? "< 1" : (file.size / 1024).toFixed(0)} KB`;
  $("drop-empty").hidden = true;
  $("drop-preview").hidden = false;
  $("analyze-btn").disabled = false;
  $("results").hidden = true;
  $("progress-card").hidden = true;
}

function clearFile() {
  currentFile = null;
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  previewUrl = null;
  $("file-input").value = "";
  $("drop-empty").hidden = false;
  $("drop-preview").hidden = true;
  $("analyze-btn").disabled = true;
  $("results").hidden = true;
  $("progress-card").hidden = true;
  $("upload-error").hidden = true;
  hideError();
}

const dz = $("dropzone");
// The dropzone is a plain container. Its only controls are the Choose image button (keyboard and mouse) and the
// Remove button, so there are no nested interactive roles. Clicking empty space in the zone also opens the picker.
$("choose-btn").addEventListener("click", (e) => { e.stopPropagation(); $("file-input").click(); });
dz.addEventListener("click", () => { if (!currentFile) $("file-input").click(); });
$("file-input").addEventListener("change", (e) => setFile(e.target.files[0]));
$("remove-btn").addEventListener("click", (e) => { e.stopPropagation(); clearFile(); });
["dragenter", "dragover"].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.add("drag"); }));
["dragleave", "drop"].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.remove("drag"); }));
dz.addEventListener("drop", (e) => setFile(e.dataTransfer.files[0]));

/* ---------- progress ---------- */
function setStep(name, cls, text) {
  const li = document.querySelector(`#steps li[data-step="${name}"]`);
  li.className = cls;
  li.querySelector(".step-status").textContent = text;
}
function resetSteps() { STEPS.forEach((s) => setStep(s, "", "pending")); }
function showError(msg) { $("error-msg").textContent = msg; $("error-msg").hidden = false; }
function hideError() { $("error-msg").hidden = true; $("fail-quality-list").hidden = true; }

/* ---------- analysis ---------- */
$("analyze-btn").addEventListener("click", analyze);

function setBusy(on) { $("busy").hidden = !on; }

async function analyze() {
  setBusy(true);
  try {
    await runAnalysis();
  } finally {
    setBusy(false);
  }
}

async function runAnalysis() {
  if (!currentFile) return;
  $("analyze-btn").disabled = true;
  $("results").hidden = true;
  $("progress-card").hidden = false;
  hideError();
  resetSteps();
  setStep("Image quality", "running", "running…");

  let data;
  try {
    // raw bytes only: the original file name is never sent to the server
    const r = await fetch("/api/analyze", {
      method: "POST", headers: { "Content-Type": "application/octet-stream" }, body: await currentFile.arrayBuffer(),
    });
    data = await r.json();
    if (!r.ok) throw new Error(data.detail || `Server error ${r.status}`);
  } catch (e) {
    setStep("Image quality", "fail", "failed");
    showError(e.message);
    $("analyze-btn").disabled = false;
    return;
  }

  for (const st of data.stages) {
    const cls = st.status === "pass" || st.status === "done" ? "done" : st.status;
    setStep(st.name, cls, `${st.status === "done" ? "done" : st.status} · ${st.ms} ms`);
  }
  if (!data.result) {
    showError("The image did not pass the minimum quality requirements, so it was not analysed:");
    renderQuality(data.quality, "fail-quality-list");
    $("fail-quality-list").hidden = false;
    $("analyze-btn").disabled = false;
    return;
  }
  render(data);
  setStep("Report generation", "done", "done");
  $("analyze-btn").disabled = false;
}

function renderQuality(q, listId = "quality-list") {
  const labels = { pass: "passed", warning: "passed with warnings", fail: "failed" };
  $("quality-summary").textContent = labels[q.status];
  const ul = $(listId);
  ul.replaceChildren();
  for (const c of q.checks) {
    const li = document.createElement("li");
    const b = document.createElement("span");
    b.className = `badge ${c.result}`;
    b.textContent = c.result;
    const d = document.createElement("span");
    const strong = document.createElement("strong");
    strong.textContent = c.name + ": ";
    d.append(strong, document.createTextNode(c.detail));
    li.append(b, d);
    ul.append(li);
  }
  $("quality-details").open = q.status !== "pass";
}

/* Missed-positive rate on the locked internal test set, with its 95% CI.
   The CI is the complement of the sensitivity CI from the API (percentile bootstrap, so 1 - bounds is exact). */
function missedPositiveSentence() {
  // If the counts and the server's sensitivity disagree, LockedStats says so in plain words (it never hides that).
  const t = INFO ? INFO.research.convnext_tiny_locked_test : null;
  return LockedStats.missedPositiveText(t, { positives: LOCKED_POSITIVES, missed: LOCKED_MISSED }).text + " ";
}

function render(d) {
  const res = d.result, positive = res.predicted_class === "Pterygium";
  const p = res.probability_pterygium, thr = res.threshold;

  const card = $("result-card");
  card.classList.toggle("positive", positive);
  card.classList.toggle("negative", !positive);
  $("result-headline").textContent = res.headline;
  $("prob-value").textContent = fmt3(p);
  $("prob-fill").style.width = `${(p * 100).toFixed(1)}%`;
  $("prob-threshold").style.left = `${(thr * 100).toFixed(1)}%`;
  $("class-value").textContent = positive ? "Positive (Pterygium)" : "Negative (No Pterygium)";
  $("thr-value").textContent = `${fmt3(thr)} (fixed during development)`;
  const f = res.fold_probabilities;
  const nPos = f.filter((x) => x >= thr).length;
  $("fold-value").textContent = `${nPos}/5 above threshold · range ${(Math.min(...f) * 100).toFixed(0)}–${(Math.max(...f) * 100).toFixed(0)}%`;
  $("borderline-note").hidden = !res.close_to_threshold;

  $("orig-img").src = previewUrl;
  $("input-img").src = d.explainability.model_input_png;
  $("cam-img").src = d.explainability.overlay_png;
  renderQuality(d.quality);

  const qualityNote = d.quality.status === "warning"
    ? " The image quality check raised warnings, which makes the result less reliable."
    : "";
  $("interp-text").textContent = positive
    ? `AI Screening Result: the model's score (${fmt3(p)}) is above its development-derived threshold ` +
      `(${fmt3(thr)}), so the image resembles images labelled "Pterygium" in the research dataset. ` +
      `This is not a diagnosis. Other conjunctival findings, blur, eyelid retraction or unusual framing can produce ` +
      `similar scores.${qualityNote}`
    : `AI Screening Result: the model's score (${fmt3(p)}) is below its development-derived threshold ` +
      `(${fmt3(thr)}), so the image resembles images labelled "No Pterygium" in the research dataset. ` +
      `This does not rule out pterygium or any other eye condition. ${missedPositiveSentence()}${qualityNote}`;

  $("sev-status").textContent = positive
    ? "No severity or grade is estimated for this image."
    : "Not applicable (no pterygium detected); no severity or grade is estimated.";

  $("r-id").textContent = `${d.image_id} (first 12 hex characters of the image's SHA-256; no file name or patient data)`;
  $("r-time").textContent = d.analysed_at_utc;
  $("r-quality").textContent = `${d.quality.status.toUpperCase()}` +
    (d.quality.status === "pass" ? "" : ` (${d.quality.checks.filter((c) => c.result !== "pass").map((c) => c.name).join(", ")})`);
  $("r-result").textContent = `${res.headline}. AI Screening Result (not a diagnosis)`;
  $("r-prob").textContent = `${fmt3(p)} (threshold ${fmt3(thr)}; fold models ${f.map(fmt3).join(", ")})`;
  $("r-input").src = d.explainability.model_input_png;
  $("r-cam").src = d.explainability.overlay_png;

  $("results").hidden = false;
  card.scrollIntoView({ behavior: "smooth", block: "start" });
}

$("print-btn").addEventListener("click", () => window.print());

/* ---------- surgical outcome status (status only: no inputs, no predictions, no probabilities) ---------- */
function listItem(text) {
  const li = document.createElement("li");
  li.textContent = text;
  return li;
}

function showSurgicalStatusError() {
  $("surg-status-error").hidden = false;
  $("surg-endpoints").replaceChildren(listRowMessage("Status unavailable."));
  $("surg-reasons").replaceChildren(listItem("No status could be loaded. Predictions remain disabled."));
}

function listRowMessage(text) {
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 2;
  td.textContent = text;
  tr.append(td);
  return tr;
}

function renderSurgicalStatus(s) {
  // Fail closed: anything other than an explicit "predictions disabled" status is treated as an error.
  if (!s || s.predictions_enabled !== false || s.status !== "unavailable" || !Array.isArray(s.endpoints)) {
    showSurgicalStatusError();
    return;
  }
  const rows = s.endpoints.map((ep) => {
    const tr = document.createElement("tr");
    const name = document.createElement("td");
    name.textContent = ep.label;
    const state = document.createElement("td");
    const tag = document.createElement("span");
    tag.className = "tag";
    tag.textContent = ep.approved ? "Approval recorded; prediction still disabled" : "NOT APPROVED";
    state.append(tag);
    tr.append(name, state);
    return tr;
  });
  $("surg-endpoints").replaceChildren(...rows);
  $("surg-reasons").replaceChildren(...s.reasons.map(listItem));
  $("surg-status-error").hidden = true;
}

async function loadSurgicalStatus() {
  try {
    const r = await fetch("/api/surgical-status", { cache: "no-store" });
    if (!r.ok) throw new Error(`status ${r.status}`);
    renderSurgicalStatus(await r.json());
  } catch (e) {
    showSurgicalStatusError();
  }
}

loadInfo();
loadSurgicalStatus();
