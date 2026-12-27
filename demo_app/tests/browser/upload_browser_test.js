"use strict";
/* Headless-browser test of the upload area, run against a real server and a real Chromium driven through the
   Chrome DevTools Protocol. It sends real key and mouse events and counts file-picker requests
   (Page.fileChooserOpened, with file-chooser interception enabled so no native dialog opens).

   Run from the repository root (needs Chromium, the project venv, and Node 22+):
     node demo_app/tests/browser/upload_browser_test.js

   Environment: CHROMIUM (default /usr/bin/chromium), BROWSER_PROFILE_DIR (default: a fresh temp dir, removed after).
   The sample photo is read from "Eye Images for testing/" and is never written anywhere. */
const { spawn } = require("node:child_process");
const net = require("node:net");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");

const ROOT = path.resolve(__dirname, "..", "..", "..");
const PYTHON = path.join(ROOT, ".venv", "bin", "python");
const SERVER = path.join(ROOT, "demo_app", "backend", "server.py");
const CHROMIUM = process.env.CHROMIUM || "/usr/bin/chromium";
const SAMPLE = path.join(ROOT, "Eye Images for testing", "normaleye1.jpeg");

const results = [];
function check(name, ok, detail = "") {
  results.push({ name, ok: !!ok });
  console.log(`  [${ok ? "PASS" : "FAIL"}] ${name}${!ok && detail ? ` -> ${detail}` : ""}`);
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function freePort() {
  return new Promise((resolve, reject) => {
    const s = net.createServer();
    s.unref();
    s.on("error", reject);
    s.listen(0, "127.0.0.1", () => { const p = s.address().port; s.close(() => resolve(p)); });
  });
}

async function waitFor(fn, timeoutMs, label) {
  const t0 = Date.now();
  for (;;) {
    try { const v = await fn(); if (v) return v; } catch (e) { /* not ready yet */ }
    if (Date.now() - t0 > timeoutMs) throw new Error(`timed out waiting for ${label}`);
    await sleep(250);
  }
}

function makeCdp(ws) {
  let nextId = 0;
  const pending = new Map();
  const events = [];
  ws.addEventListener("message", (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id !== undefined && pending.has(m.id)) {
      const { resolve, reject } = pending.get(m.id);
      pending.delete(m.id);
      if (m.error) reject(new Error(JSON.stringify(m.error))); else resolve(m.result);
    } else if (m.method) {
      events.push(m);
    }
  });
  return {
    send(method, params = {}) {
      const id = ++nextId;
      return new Promise((resolve, reject) => {
        pending.set(id, { resolve, reject });
        ws.send(JSON.stringify({ id, method, params }));
      });
    },
    count: (method) => events.filter((e) => e.method === method).length,
    problems: () => events.filter((e) =>
      e.method === "Runtime.exceptionThrown" ||
      (e.method === "Runtime.consoleAPICalled" && ["error", "warning", "assert"].includes(e.params.type))),
  };
}

async function evaluate(cdp, expr) {
  const r = await cdp.send("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(`page error: ${r.exceptionDetails.text}`);
  return r.result.value;
}

const KEYS = {
  Tab: { key: "Tab", code: "Tab", vk: 9 },
  Enter: { key: "Enter", code: "Enter", vk: 13, text: "\r" },
  Space: { key: " ", code: "Space", vk: 32, text: " " },
};
async function press(cdp, name) {
  const k = KEYS[name];
  const base = { key: k.key, code: k.code, windowsVirtualKeyCode: k.vk, nativeVirtualKeyCode: k.vk };
  await cdp.send("Input.dispatchKeyEvent", { type: k.text ? "keyDown" : "rawKeyDown", text: k.text, ...base });
  await cdp.send("Input.dispatchKeyEvent", { type: "keyUp", ...base });
  await sleep(150);
}

async function clickSelector(cdp, sel) {
  const p = await evaluate(cdp, `(() => {
    const el = document.querySelector(${JSON.stringify(sel)});
    el.scrollIntoView({ block: "center" });
    const b = el.getBoundingClientRect();
    return { x: b.left + b.width / 2, y: b.top + b.height / 2 };
  })()`);
  await cdp.send("Input.dispatchMouseEvent", { type: "mousePressed", x: p.x, y: p.y, button: "left", clickCount: 1 });
  await cdp.send("Input.dispatchMouseEvent", { type: "mouseReleased", x: p.x, y: p.y, button: "left", clickCount: 1 });
  await sleep(150);
}

const activeId = (cdp) => evaluate(cdp, `(() => {
  const e = document.activeElement;
  return e ? (e.id || e.tagName.toLowerCase()) : "none";
})()`);

async function tabUntil(cdp, targetId, max = 40) {
  const seen = [];
  for (let i = 0; i < max; i++) {
    await press(cdp, "Tab");
    const a = await activeId(cdp);
    seen.push(a);
    if (a === targetId) return { reached: true, seen };
  }
  return { reached: false, seen };
}

async function loadPage(cdp, url) {
  const before = cdp.count("Page.loadEventFired");
  await cdp.send("Page.navigate", { url });
  await waitFor(() => cdp.count("Page.loadEventFired") > before, 30000, "page load");
  await waitFor(() => evaluate(cdp, `!!document.querySelector("#surg-endpoints .tag")`), 30000, "status card");
}

async function setInputFile(cdp, filePath) {
  const { root } = await cdp.send("DOM.getDocument", { depth: -1 });
  const { nodeId } = await cdp.send("DOM.querySelector", { nodeId: root.nodeId, selector: "#file-input" });
  await cdp.send("DOM.setFileInputFiles", { nodeId, files: [filePath] });
  await sleep(300);
}

/* Build a small PNG in the page and dispatch real DragEvents with it, as a browser does when a file is dropped. */
async function dropSyntheticPng(cdp) {
  return evaluate(cdp, `(async () => {
    const c = document.createElement("canvas"); c.width = 96; c.height = 96;
    const g = c.getContext("2d"); g.fillStyle = "#8a6a4a"; g.fillRect(0, 0, 96, 96);
    g.fillStyle = "#e8d8c0"; g.beginPath(); g.arc(48, 48, 30, 0, 2 * Math.PI); g.fill();
    const blob = await new Promise((r) => c.toBlob(r, "image/png"));
    const file = new File([blob], "drop-test.png", { type: "image/png" });
    const dt = new DataTransfer(); dt.items.add(file);
    const dz = document.getElementById("dropzone");
    const ev = (t) => new DragEvent(t, { dataTransfer: dt, bubbles: true, cancelable: true });
    dz.dispatchEvent(ev("dragenter")); const during = dz.classList.contains("drag");
    dz.dispatchEvent(ev("dragover"));
    dz.dispatchEvent(ev("dragleave")); const afterLeave = dz.classList.contains("drag");
    dz.dispatchEvent(ev("dragenter"));
    dz.dispatchEvent(ev("drop"));
    return { during, afterLeave, previewShown: !document.getElementById("drop-preview").hidden };
  })()`);
}

async function main() {
  const port = await freePort();
  const cdpPort = await freePort();
  const profile = process.env.BROWSER_PROFILE_DIR || fs.mkdtempSync(path.join(os.tmpdir(), "pterygium-browser-"));
  const url = `http://127.0.0.1:${port}/`;
  const server = spawn(PYTHON, [SERVER, "--port", String(port)],
    { cwd: ROOT, env: { ...process.env, PYTHONDONTWRITEBYTECODE: "1" }, stdio: "ignore" });
  let chrome = null;
  let ws = null;
  try {
    await waitFor(() => fetch(`${url}api/info`).then((r) => r.ok), 300000, "server");
    chrome = spawn(CHROMIUM, ["--headless=new", "--no-sandbox", "--disable-gpu", "--window-size=1280,1000",
      `--remote-debugging-port=${cdpPort}`, `--user-data-dir=${profile}`, "about:blank"], { stdio: "ignore" });
    const target = await waitFor(() => fetch(`http://127.0.0.1:${cdpPort}/json/list`).then((r) => r.json())
      .then((t) => t.find((x) => x.type === "page")), 30000, "browser");
    ws = new WebSocket(target.webSocketDebuggerUrl);
    await new Promise((res, rej) => { ws.addEventListener("open", res); ws.addEventListener("error", rej); });
    const cdp = makeCdp(ws);
    for (const d of ["Page.enable", "Runtime.enable", "DOM.enable"]) await cdp.send(d);
    await cdp.send("Page.setInterceptFileChooserDialog", { enabled: true });

    console.log("\n1. Structure");
    await loadPage(cdp, url);
    const structure = await evaluate(cdp, `(() => {
      const dz = document.getElementById("dropzone");
      return { noRole: !dz.hasAttribute("role"), noTab: !dz.hasAttribute("tabindex"),
               noNested: dz.querySelectorAll("[role],[tabindex]").length === 0,
               chooseIsButton: document.getElementById("choose-btn").tagName === "BUTTON",
               removeIsButton: document.getElementById("remove-btn").tagName === "BUTTON" };
    })()`);
    check("dropzone has no role or tabindex (no interactive container)", structure.noRole && structure.noTab);
    check("no nested interactive controls inside the dropzone", structure.noNested);
    check("Choose image and Remove are real buttons", structure.chooseIsButton && structure.removeIsButton);
    const statusOk = await evaluate(cdp, `document.querySelectorAll("#surg-endpoints .tag").length === 2 &&
      [...document.querySelectorAll("#surg-endpoints .tag")].every((t) => t.textContent === "NOT APPROVED")`);
    check("surgical status card shows both endpoints NOT APPROVED", statusOk);

    console.log("\n2. Tab navigation and focus-visible");
    await loadPage(cdp, url);
    const tab = await tabUntil(cdp, "choose-btn");
    check("Tab reaches the Choose image button", tab.reached, tab.seen.join(" > "));
    check("Tab never focuses the dropzone container", !tab.seen.includes("dropzone"), tab.seen.join(" > "));
    check("Choose image shows a focus-visible indicator",
      await evaluate(cdp, `document.getElementById("choose-btn").matches(":focus-visible")`));
    check("dropzone border highlights while its button has focus",
      await evaluate(cdp, `document.getElementById("dropzone").matches(":has(:focus-visible)")`));

    console.log("\n3. Enter / Space / mouse open the picker, and only once each");
    let before = cdp.count("Page.fileChooserOpened");
    await press(cdp, "Enter");
    await sleep(700);
    let delta = cdp.count("Page.fileChooserOpened") - before;
    check("Enter on Choose image opens the picker exactly once", delta === 1, `opened ${delta} time(s)`);

    before = cdp.count("Page.fileChooserOpened");
    await press(cdp, "Space");
    await sleep(700);
    delta = cdp.count("Page.fileChooserOpened") - before;
    check("Space on Choose image opens the picker exactly once", delta === 1, `opened ${delta} time(s)`);

    before = cdp.count("Page.fileChooserOpened");
    await clickSelector(cdp, "#choose-btn");
    await sleep(700);
    delta = cdp.count("Page.fileChooserOpened") - before;
    check("mouse click on Choose image opens the picker exactly once", delta === 1, `opened ${delta} time(s)`);

    before = cdp.count("Page.fileChooserOpened");
    await clickSelector(cdp, ".drop-main");
    await sleep(700);
    delta = cdp.count("Page.fileChooserOpened") - before;
    check("click on the dropzone's empty area opens the picker exactly once", delta === 1, `opened ${delta} time(s)`);

    console.log("\n4. Selecting a file, then Tab to Remove, Enter on Remove");
    await loadPage(cdp, url);
    await setInputFile(cdp, SAMPLE);
    const loaded = await evaluate(cdp, `({
      previewShown: !document.getElementById("drop-preview").hidden,
      emptyHidden: document.getElementById("drop-empty").hidden,
      analyzeEnabled: !document.getElementById("analyze-btn").disabled,
      nameHidden: !document.getElementById("preview-info").textContent.includes("normaleye1") })`);
    check("selecting a file shows the preview and enables Analyze", loaded.previewShown && loaded.emptyHidden && loaded.analyzeEnabled);
    check("the file name is not shown", loaded.nameHidden);
    before = cdp.count("Page.fileChooserOpened");
    const tabRemove = await tabUntil(cdp, "remove-btn");
    check("Tab reaches Remove once a file is loaded", tabRemove.reached, tabRemove.seen.join(" > "));
    check("Choose image is skipped while hidden", !tabRemove.seen.includes("choose-btn"), tabRemove.seen.join(" > "));
    await press(cdp, "Enter");
    await sleep(400);
    const cleared = await evaluate(cdp, `({
      previewHidden: document.getElementById("drop-preview").hidden,
      emptyShown: !document.getElementById("drop-empty").hidden,
      analyzeDisabled: document.getElementById("analyze-btn").disabled })`);
    check("Enter on Remove clears the photo", cleared.previewHidden && cleared.emptyShown && cleared.analyzeDisabled);
    check("Remove does not open the file picker", cdp.count("Page.fileChooserOpened") === before);

    console.log("\n5. Choose image still works after Remove (independent controls)");
    before = cdp.count("Page.fileChooserOpened");
    await clickSelector(cdp, "#choose-btn");
    await sleep(700);
    delta = cdp.count("Page.fileChooserOpened") - before;
    check("Choose image opens the picker once after Remove", delta === 1, `opened ${delta} time(s)`);

    console.log("\n6. Drag and drop");
    const drop = await dropSyntheticPng(cdp);
    check("dragenter highlights the dropzone", drop.during === true);
    check("dragleave removes the highlight", drop.afterLeave === false);
    check("dropping an image shows the preview", drop.previewShown === true);
    await clickSelector(cdp, "#remove-btn");
    const afterDropRemove = await evaluate(cdp, `document.getElementById("drop-preview").hidden`);
    check("Remove clears a dropped image", afterDropRemove === true);

    console.log("\n7. Analyze a real photo after upload (existing behaviour)");
    await setInputFile(cdp, SAMPLE);
    const pickerBefore = cdp.count("Page.fileChooserOpened");
    await clickSelector(cdp, "#analyze-btn");
    await waitFor(() => evaluate(cdp, `!document.getElementById("results").hidden`), 180000, "analysis results");
    const headline = await evaluate(cdp, `document.getElementById("result-headline").textContent`);
    check("analysis shows a result headline", typeof headline === "string" && headline.length > 0, `headline=${headline}`);
    check("analysis does not open the file picker", cdp.count("Page.fileChooserOpened") === pickerBefore);

    console.log("\n8. Page errors and console warnings");
    const problems = cdp.problems();
    check("no uncaught page errors or console errors/warnings during the run", problems.length === 0,
      problems.length ? JSON.stringify(problems.slice(0, 3).map((p) => p.params || p)).slice(0, 300) : "");
  } finally {
    try { if (ws) ws.close(); } catch (e) { /* closing */ }
    if (chrome) chrome.kill();
    server.kill();
    await sleep(500);
    if (!process.env.BROWSER_PROFILE_DIR) fs.rmSync(profile, { recursive: true, force: true });
  }
}

main().then(() => {
  const failed = results.filter((r) => !r.ok);
  console.log(`\nBrowser checks: ${results.length - failed.length}/${results.length} passed.`);
  console.log(failed.length ? "RESULT: FAILED" : "RESULT: PASSED (headless Chromium; this is not clinical validation)");
  process.exit(failed.length ? 1 : 0);
}).catch((e) => {
  console.error(`RUNNER ERROR: ${e.message}`);
  process.exit(2);
});
