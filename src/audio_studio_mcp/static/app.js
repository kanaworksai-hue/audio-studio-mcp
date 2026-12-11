// Audio Studio web UI. Plain JS, no build step. Talks to /api (see web.py).
// Load order: i18n.js, wave.js, editor.js, app.js (this file boots the page).
"use strict";

const $ = (sel, root = document) => root.querySelector(sel);
const state = {
  lang: "en",
  status: null,
  loaded: false,          // model loaded (from /api/jobs while polling)
  jobs: new Map(),        // id -> job view from the server
  expect: new Map(),      // id -> audio seconds the job will produce (for the estimate)
  presets: new Map(),     // export job id -> preset it was made with (names its result)
  polling: false,
  lib: { items: [], total: 0, query: "", kind: "" },
};
const PAGE = 50;
const RESTORE_JOBS = 8;
const TYPES = ["music", "instrument", "sfx"];

// Example prompts per type: a click fills the form. Prompts stay English (the
// model's language); the chip label is translated.
const EXAMPLES = {
  music: [
    { key: "lofi", prompt: "Lo-fi hip-hop chill track with mellow electric piano, soft vinyl crackle, low-pass filtered drums and soft plucked bass for a relaxed, dreamy vibe.", seconds: 60, bpm: 80 },
    { key: "chiptune", prompt: "Upbeat 8-bit chiptune adventure theme with bright square-wave lead, bubbly arpeggios and punchy noise drums, cheerful and energetic.", seconds: 45, bpm: 140 },
    { key: "epic", prompt: "Epic orchestral battle music with driving staccato strings, powerful brass fanfares, thundering taiko drums and a heroic, urgent mood.", seconds: 90, bpm: 120 },
    { key: "ambient", prompt: "Calm ambient soundscape with warm evolving synth pads, gentle felt piano notes and distant shimmering textures, peaceful and spacious.", seconds: 120 },
  ],
  instrument: [
    { key: "guitar", prompt: "Fingerpicked nylon-string acoustic guitar loop, warm and intimate, close-mic recording with soft room tone.", seconds: 12, bpm: 90 },
    { key: "drums", prompt: "Tight funk drum loop with crisp snare, punchy kick and swung closed hi-hats, dry studio recording.", seconds: 8, bpm: 100 },
    { key: "pad", prompt: "Lush analog synth pad sustaining a minor chord, slow filter sweep, wide stereo and soft reverb.", seconds: 16 },
  ],
  sfx: [
    { key: "glass", prompt: "", source: "glass bottle", action: "shattering on impact, fragments scattering", material: "thick green glass, sharp bright transient", space: "concrete floor, close-up, dry", seconds: 3 },
    { key: "footsteps", prompt: "", source: "footsteps", action: "slow walking, steady pace", material: "leather boots on gravel", space: "outdoors, close-up", seconds: 5 },
    { key: "rain", prompt: "Steady rain on a window with occasional distant thunder rumbles.", source: "", action: "", material: "", space: "indoors, cozy room", seconds: 12 },
    { key: "ui", prompt: "", source: "soft UI confirm chime", action: "short bright two-note rise", material: "clean synthetic bell tone", space: "dry, close", seconds: 1.5 },
    { key: "door", prompt: "", source: "old wooden door", action: "slowly creaking open then closing with a thud", material: "worn wood, rusty metal hinges", space: "small stone room, slight reverb", seconds: 4 },
  ],
};
// Length presets per type (seconds).
const DURATIONS = {
  music: [30, 60, 120, 180],
  instrument: [8, 12, 20, 30],
  sfx: [1.5, 3, 5, 10],
};

// ── i18n ───────────────────────────────────────────────────────────────────
function pickLang(pref) {
  if (pref && pref !== "auto" && I18N[pref]) return pref;
  for (const l of navigator.languages || [navigator.language || "en"]) {
    const base = l.toLowerCase().split("-")[0];
    if (I18N[base]) return base;
  }
  return "en";
}
function t(key, vars) {
  let s = (I18N[state.lang] && I18N[state.lang][key]) ?? I18N.en[key] ?? key;
  if (vars) s = s.replace(/\{(\w+)\}/g, (_, k) => (k in vars ? vars[k] : `{${k}}`));
  return s;
}
function applyI18n() {
  document.documentElement.lang = state.lang === "zh" ? "zh-CN" : state.lang;
  document.querySelectorAll("[data-i18n]").forEach((n) => { n.textContent = t(n.dataset.i18n); });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((n) => { n.placeholder = t(n.dataset.i18nPlaceholder); });
  document.querySelectorAll("[data-i18n-title]").forEach((n) => { n.title = t(n.dataset.i18nTitle); });
  document.querySelectorAll("[data-i18n-aria-label]").forEach((n) => { n.setAttribute("aria-label", t(n.dataset.i18nAriaLabel)); });
  updateTypeUI();
  renderThemeButton();
  renderStatus();
  renderJobs();
  renderLibrary();
  renderKinds();
  renderSpeechExamples();
  renderSpeechSetup();
  renderSpeechRefs();
  Editor.applyI18n();
}

// ── helpers ────────────────────────────────────────────────────────────────
function el(tag, attrs = {}, ...children) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === "class") n.className = v;
    else if (k === "text") n.textContent = v;
    else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
    else if (k === "dataset") Object.assign(n.dataset, v);
    else n.setAttribute(k, v === true ? "" : v);
  }
  for (const c of children.flat()) if (c != null) n.append(c);
  return n;
}
// replaceChildren that keeps keyboard focus on the same position (chips and
// radios are rebuilt on every change and status refresh)
function replaceKeepFocus(box, ...children) {
  const i = [...box.querySelectorAll("button, input")].indexOf(document.activeElement);
  box.replaceChildren(...children);
  if (i >= 0) { const n = box.querySelectorAll("button, input")[i]; if (n) n.focus({ preventScroll: true }); }
}
function fmtTime(sec) {
  sec = Math.max(0, Math.round(sec || 0));
  const m = Math.floor(sec / 60), s = sec % 60;
  return `${m}:${String(s).padStart(2, "0")}`;
}
function fmtLen(sec) {
  if (typeof sec !== "number") return "";
  return sec < 60 ? `${sec.toFixed(sec < 10 ? 1 : 0)} s` : fmtTime(sec);
}
function fmtDate(epoch) {
  const loc = state.lang === "zh" ? "zh-CN" : state.lang;
  return new Date(epoch * 1000).toLocaleString(loc, { year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" });
}
function audioUrl(file, download) {
  return `/api/audio/${encodeURIComponent(file)}${download ? "?download=1" : ""}`;
}
function baseName(p) { return String(p).split(/[\\/]/).pop(); }
function typing(e) {
  const n = e.target;
  return n && (n.isContentEditable || ["INPUT", "TEXTAREA", "SELECT"].includes(n.tagName));
}

let toastTimer;
function toast(msg, action) {
  const n = $("#toast");
  // replaceChildren would print a null as the text "null"
  n.replaceChildren(el("span", { text: msg }), ...(action ? [el("button", { class: "link-btn toast-act", type: "button", text: action.label,
    onclick: () => { n.hidden = true; action.run(); } })] : []));
  n.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { n.hidden = true; }, action ? 6000 : 2200);
}
async function copyText(text) {
  try { await navigator.clipboard.writeText(text); toast(t("toast.copied")); }
  catch { toast(t("toast.copyFailed")); }
}

async function api(path, opts = {}) {
  const init = { ...opts, headers: { ...(opts.headers || {}) } };
  if (opts.json !== undefined) {
    init.method = init.method || "POST";
    init.headers["Content-Type"] = "application/json";
    init.body = JSON.stringify(opts.json);
  }
  let res;
  try { res = await fetch(path, init); }
  catch { const e = new Error(t("err.network")); e.network = true; throw e; }
  const body = await res.json().catch(() => ({}));
  if (!res.ok) { const e = new Error(body.error || res.statusText); e.body = body; e.status = res.status; throw e; }
  return body;
}

// A small "⋯" menu (details/summary) for secondary actions.
function moreMenu(items) {
  const menu = el("details", { class: "menu" },
    el("summary", { class: "menu-btn", "aria-label": t("act.more"), title: t("act.more") }, "⋯"),
    el("div", { class: "menu-list", role: "menu" }, items.filter(Boolean).map(([label, run]) =>
      el("button", { type: "button", role: "menuitem", text: label, onclick: () => { menu.open = false; run(); } }))));
  return menu;
}
document.addEventListener("click", (e) => {
  document.querySelectorAll("details.menu[open]").forEach((m) => { if (!m.contains(e.target)) m.open = false; });
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") document.querySelectorAll("details.menu[open]").forEach((m) => { m.open = false; m.querySelector("summary").focus(); });
});

// ── theme / language settings ────────────────────────────────────────────────
function initSettings() {
  // Light / follow the system / dark. "system" is the default and is not saved.
  const buttons = [...$("#theme").querySelectorAll("[role=radio]")];
  const setMode = (mode) => {
    if (mode === "system") { delete document.documentElement.dataset.theme; localStorage.removeItem("as.theme"); }
    else { document.documentElement.dataset.theme = mode; localStorage.setItem("as.theme", mode); }
    renderThemeButton();
    window.dispatchEvent(new Event("as:theme"));
  };
  buttons.forEach((btn, i) => {
    btn.addEventListener("click", () => setMode(btn.dataset.mode));
    btn.addEventListener("keydown", (e) => {  // radio group: arrows move and select
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      const next = buttons[(i + (e.key === "ArrowRight" ? 1 : buttons.length - 1)) % buttons.length];
      next.focus(); setMode(next.dataset.mode); e.preventDefault();
    });
  });
  const lang = localStorage.getItem("as.lang") || "auto";
  $("#lang").value = lang;
  state.lang = pickLang(lang);
  $("#lang").addEventListener("change", (e) => {
    const v = e.target.value;
    if (v === "auto") localStorage.removeItem("as.lang"); else localStorage.setItem("as.lang", v);
    state.lang = pickLang(v);
    applyI18n();
  });
}

function renderThemeButton() {
  const mode = document.documentElement.dataset.theme || "system";
  for (const btn of $("#theme").querySelectorAll("[role=radio]")) {
    const on = btn.dataset.mode === mode;
    btn.setAttribute("aria-checked", String(on));
    btn.tabIndex = on ? 0 : -1;
  }
}

// ── pages ────────────────────────────────────────────────────────────────────
// Hash routes: #generate, #library, #edit/<file name>
function showPage(name, push = true) {
  document.querySelectorAll(".tabs [role=tab]").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.page === name)));
  document.querySelectorAll(".page").forEach((p) => { p.hidden = p.id !== `page-${name}`; });
  const hash = name === "edit" && Editor.file ? `#edit/${encodeURIComponent(Editor.file)}` : `#${name}`;
  if (push && location.hash !== hash) history.replaceState(null, "", hash);
  if (name === "library") loadLibrary(true);
  if (name === "speech" && speechSource() === "reference") loadSpeechRefs();
  if (name === "edit") Editor.shown();
  else Editor.hidden();
}
function openEditor(file, { task } = {}) {
  if (task) Editor.setTask(task);
  Editor.open(file);
  showPage("edit");
}
function download(file) {
  const a = el("a", { href: audioUrl(file, true), download: file });
  document.body.append(a); a.click(); a.remove();
}
function route() {
  const h = location.hash;
  let file = null;
  if (h.startsWith("#edit/")) {
    try { file = decodeURIComponent(h.slice(6)); } catch { file = null; }  // malformed link
  }
  if (file) openEditor(file);
  else showPage(["#library", "#edit", "#songs", "#speech"].includes(h) ? h.slice(1) : "generate", false);
}
function initTabs() {
  document.querySelectorAll(".tabs [role=tab]").forEach((b) => b.addEventListener("click", () => showPage(b.dataset.page)));
  window.addEventListener("hashchange", route);  // typed or pasted links
  route();
  // arrow keys move between tabs (WAI-ARIA tabs pattern)
  document.querySelectorAll("[role=tablist]").forEach((list) => list.addEventListener("keydown", (e) => {
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    const tabs = [...list.querySelectorAll("[role=tab]")], i = tabs.indexOf(document.activeElement);
    if (i < 0) return;
    const next = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
    next.focus(); next.click(); e.preventDefault();
  }));
}

// ── status bar ───────────────────────────────────────────────────────────────
function renderStatus() {
  const box = $("#model-state"), text = $("#model-text"), s = state.status;
  if (!s) { box.dataset.state = "error"; text.textContent = t("status.offline"); $("#unload").disabled = true; return; }
  const busy = s.jobs.running > 0, loaded = s.loaded || Boolean(s.speech && s.speech.loaded);
  box.dataset.state = busy ? "busy" : loaded ? "loaded" : "idle";
  text.textContent = busy ? t("status.working") : loaded ? t("status.loaded") : t("status.notLoaded");
  box.title = `${s.backend} — ${s.model}`;
  $("#version").textContent = `v${s.version}`;
  $("#unload").hidden = !loaded;
  $("#unload").disabled = busy;
  $("#queue-info").textContent = (s.jobs.running || s.jobs.queued) ? t("jobs.queueInfo", s.jobs) : "";
  $("#lib-folder").textContent = t("lib.folder", { dir: s.output_dir });
  updateDurationUI();
  renderSongSetup();
  renderSpeechSetup();
}
async function refreshStatus() {
  try { state.status = await api("/api/status"); state.loaded = state.status.loaded; }
  catch { state.status = null; }
  renderStatus();
}
async function unloadModel() {
  $("#unload").disabled = true;
  try {
    const r = await api("/api/unload", { json: {} });
    toast(r.unloaded ? t("status.unloaded") : t("status.nothingToUnload"));
  } catch (e) { toast(e.message); }
  refreshStatus();
}

// ── generate form ────────────────────────────────────────────────────────────
const form = () => $("#gen-form");
const field = (name) => form().elements.namedItem(name);
function currentType() { return field("audio_type").value; }
function defaultSeconds(type) { return state.status ? state.status.default_seconds[type] : null; }
function updateDurationUI() {
  const type = currentType(), d = defaultSeconds(type);
  const input = $("#duration_seconds");
  input.placeholder = d ? String(d) : "";
  if (state.status) input.max = String(state.status.max_seconds);
  const max = state.status ? state.status.max_seconds : 380;
  $("#duration-hint").textContent = t("gen.durationHint", { def: d ?? "—", max });
  const empty = input.value.trim() === "", cur = Number(input.value), auto = empty || cur === d;
  input.title = t("gen.durationHint", { def: d ?? "—", max });
  replaceKeepFocus($("#durations"),
    el("button", { type: "button", class: "chip", "aria-pressed": String(auto), text: t("gen.durationAuto", { def: d ?? "—" }),
      onclick: () => { input.value = ""; updateDurationUI(); } }),
    ...DURATIONS[type].filter((s) => s <= max && s !== d).map((s) =>
      el("button", { type: "button", class: "chip", "aria-pressed": String(!empty && cur === s), text: `${s} s`,
        onclick: () => { input.value = s; updateDurationUI(); } })));
}
function updateTypeUI() {
  const type = currentType(), sfx = type === "sfx";
  $("#sfx-fields").hidden = !sfx;
  $("#bpm-field").hidden = sfx;
  $("#type-hint").textContent = t(`type.${type}Hint`);
  $("#prompt-label").textContent = t(`gen.prompt.${type}`);
  $("#prompt-hint").textContent = t(`gen.promptHint.${type}`);
  $("#prompt").placeholder = t(`gen.promptPh.${type}`);
  $("#examples").replaceChildren(el("span", { class: "chips-label muted small", text: t("gen.tryExample") }),
    ...EXAMPLES[type].map((ex) => el("button", { type: "button", class: "chip", text: t(`ex.${ex.key}`),
      title: ex.prompt || [ex.source, ex.action, ex.material, ex.space].filter(Boolean).join(", "),
      onclick: () => applyExample(type, ex) })));
  updateDurationUI();
  updateSubmitLabel();
}
function applyExample(type, ex) {
  field("audio_type").value = type;
  $("#prompt").value = ex.prompt || "";
  for (const [k, v] of [["sound_source", ex.source], ["sound_action", ex.action], ["sound_material", ex.material], ["sound_space", ex.space]]) field(k).value = v || "";
  $("#duration_seconds").value = ex.seconds ?? "";
  $("#bpm").value = ex.bpm ?? "";
  clearErrors();
  updateTypeUI();
  $("#prompt").focus();
}
function updateSubmitLabel() {
  const n = parseInt(field("variations").value, 10) || 1;
  $("#gen-submit").textContent = n > 1 ? t("gen.submitN", { n }) : t("gen.submit");
}
const ADV_FIELDS = ["seed", "cfg", "steps", "peak_ceiling_db", "negative_prompt", "title"];
function updateAdvancedDot() {
  $("#adv-dot").hidden = !ADV_FIELDS.some((k) => field(k).value.trim() !== "");
}

function renderSongSetup() {
  const song = state.status?.songs;
  if (!song) return;
  const mode = $("#song-mode").value;
  const hasWeights = song.installed_modes[mode];
  const preflight = $("#song-preflight");
  const ram = song.preflight?.reason === "installed_ram" ? song.preflight : null;
  preflight.textContent = song.preflight_error || (ram ? t("song.preflightRam", { recommended: ram.recommended_gib, detected: ram.detected_gib }) : "");
  preflight.hidden = !preflight.textContent;
  $("#song-unsupported").hidden = song.supported;
  $("#song-setup").hidden = !song.supported || Boolean(song.preflight_error) || hasWeights;
  const runtimeProblem = $("#song-runtime-problem");
  runtimeProblem.textContent = song.runtime_missing ? t("song.runtimeMissing") : song.runtime_problem || "";
  runtimeProblem.hidden = !song.runtime_problem;
  $("#song-setup-command").textContent = song.setup_command + (mode === "quality" ? " --profile quality" : "");
  $("#song-submit").disabled = !song.supported || Boolean(song.preflight_error) || !hasWeights;
}

function queueSong(args) {
  const box = $("#song-error");
  box.hidden = true;
  return queueJob("generate_song", args, {
    onError: (e) => { box.textContent = e.message; box.hidden = false; },
  });
}

function initSongForm() {
  const form = $("#song-form");
  const length = $("#song-length"), shortHint = $("#song-short-hint");
  function updateShortHint() {
    shortHint.hidden = !(length.valueAsNumber <= 30);
    length.setAttribute("aria-describedby", shortHint.hidden ? "" : shortHint.id);
  }
  length.addEventListener("input", updateShortHint);
  updateShortHint();
  $("#song-mode").addEventListener("change", renderSongSetup);
  $("#song-copy-setup").addEventListener("click", () => copyText($("#song-setup-command").textContent));
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const data = new FormData(form), args = {
      lyrics: data.get("lyrics"), style: data.get("style"), duration_seconds: Number(data.get("duration_seconds")),
      mode: data.get("mode"),
    };
    if (data.get("title").trim()) args.title = data.get("title").trim();
    for (const name of ["seed", "wait_budget_seconds"]) {
      if (data.get(name) !== "") args[name] = Number(data.get(name));
    }
    queueSong(args);
  });
}


// ── speech page ──────────────────────────────────────────────────────────────
// Japanese text, an English delivery tag first; captions are Japanese.
const SPEECH_EXAMPLES = [
  { key: "narration", text: "[calm, measured narration] 遠い昔、山あいの小さな村に、ひとりの職人が住んでいました。", caption: "落ち着いた低めの女性の声" },
  { key: "announce", text: "[cheerful, energetic announcer] お待たせしました！まもなく開演です。", caption: "明るく張りのある若い男性の声" },
  { key: "whisper", text: "[tense, quiet] <whisper>ここだけの話です。</whisper>誰にも言わないでくださいね。", caption: "やわらかい若い女性の声" },
  { key: "game", text: "[determined, heroic] ここで負けるわけにはいかない。行くぞ！", caption: "力強い青年の声", style: "叫ぶように、力強く" },
];
const SPEECH_TOOLS = ["generate_speech", "voices"];
const speechForm = () => $("#speech-form");
const speechField = (name) => speechForm().elements.namedItem(name);
let speechRefs = [];  // output-folder files offered as reference audio
function speechSource() { return speechField("source").value; }
function precisionLabel(tier) { return t(`speech.prec.${tier}`); }
function renderSpeechSetup() {
  const sp = state.status?.speech;
  if (!sp) return;
  const installed = new Set(sp.installed);
  $("#speech-unsupported").hidden = sp.supported;
  $("#speech-env-error").textContent = sp.env_error || "";
  $("#speech-env-error").hidden = !sp.env_error;
  const sel = $("#speech-precision"), cur = sel.value;
  const opt = (value, label) => el("option", { value, text: label });
  const mark = (tier) => installed.has(tier) ? "" : t("speech.notInstalled");
  const options = [["", t(sp.env ? "speech.prec.server" : "speech.prec.auto", { tier: precisionLabel(sp.default || "16bit") }) + (sp.default ? mark(sp.default) : "")],
    ...sp.tiers.map((tier) => [tier, precisionLabel(tier) + mark(tier)])];
  // rebuilt only on a change: a rebuild closes an open dropdown (status refreshes every 5 s)
  if (sel.dataset.sig !== JSON.stringify(options)) {
    sel.dataset.sig = JSON.stringify(options);
    replaceKeepFocus(sel, ...options.map(([v, label]) => opt(v, label)));
    sel.value = [...sel.options].some((o) => o.value === cur) ? cur : "";
  }
  const want = sel.value || sp.default;
  const ready = sp.supported && installed.has(want);
  $("#speech-setup").hidden = !sp.supported || ready;
  $("#speech-setup-command").textContent = sp.setup_command + (want && want !== sp.auto ? ` --precision ${want}` : "");
  $("#speech-submit").disabled = !ready;
  // saved voices
  const voice = $("#speech-voice"), chosen = voice.value, vsig = JSON.stringify([state.lang, sp.voices]);
  if (voice.dataset.sig !== vsig) {
    voice.dataset.sig = vsig;
    replaceKeepFocus(voice, ...(sp.voices.length ? sp.voices.map((n) => opt(n, n))
      : [el("option", { value: "", text: t("speech.noVoices"), disabled: true, selected: true })]));
    if (sp.voices.includes(chosen)) voice.value = chosen;
  }
  $("#speech-voice-delete").disabled = !sp.voices.length;
  $("#speech-saved-hint").textContent = t("speech.savedHint");
}
function renderSpeechRefs() {
  const sel = $("#speech-ref"), cur = sel.value;
  const items = speechRefs.map((it) => {
    const m = it.meta || {};
    const name = m.title || (m.kind === "speech" && m.text ? m.text.replace(/^\[[^\]]*\]\s*/, "").slice(0, 40) : "") || it.file;
    return el("option", { value: it.path, text: `${name} · ${fmtLen(it.seconds)}`, title: it.file });
  });
  replaceKeepFocus(sel, ...(items.length ? items : [el("option", { value: "", text: t("speech.noRefs"), disabled: true, selected: true })]));
  if (speechRefs.some((it) => it.path === cur)) sel.value = cur;
}
async function loadSpeechRefs() {
  try { speechRefs = (await api("/api/library?limit=200")).items.filter((it) => (it.seconds ?? 1) <= 120); }
  catch { speechRefs = []; }
  renderSpeechRefs();
}
function updateSpeechSource() {
  const src = speechSource();
  $("#speech-caption-field").hidden = src !== "caption";
  $("#speech-saved-field").hidden = src !== "saved";
  $("#speech-ref-field").hidden = src !== "reference";
  if (src === "reference") loadSpeechRefs();
}
function renderSpeechExamples() {
  $("#speech-examples").replaceChildren(el("span", { class: "chips-label muted small", text: t("gen.tryExample") }),
    ...SPEECH_EXAMPLES.map((ex) => el("button", { type: "button", class: "chip", text: t(`speech.ex.${ex.key}`), title: ex.text,
      onclick: () => {
        speechField("text").value = ex.text;
        if (speechSource() === "caption") speechField("voice_caption").value = ex.caption;
        speechField("style_caption").value = ex.style || "";
        clearErrors(speechForm(), $("#speech-error"));
        speechField("text").focus();
      } })));
  const n = parseInt(speechField("variations").value, 10) || 1;
  $("#speech-submit").textContent = n > 1 ? t("speech.submitN", { n }) : t("speech.submit");
}
function queueSpeech(args) {
  const box = $("#speech-error");
  clearErrors(speechForm(), box);
  return queueJob("generate_speech", args, {
    onError: (e) => showFormError(e.message, e.body && e.body.fields, speechForm(), box, $("#speech-advanced")),
  });
}
function speechFail(msg, name) {
  const box = $("#speech-error");
  showFormError(msg, null, speechForm(), box, null);
  const n = name && speechField(name);
  if (n && n.setAttribute) { n.setAttribute("aria-invalid", "true"); n.focus(); }
}
function readSpeechForm() {
  const f = speechForm(), args = { text: speechField("text").value.trim(), variations: parseInt(speechField("variations").value, 10) || 1 };
  const src = speechSource();
  if (src === "caption") { const c = speechField("voice_caption").value.trim(); if (c) args.voice_caption = c; }
  if (src === "saved" && speechField("voice").value) args.voice = speechField("voice").value;
  if (src === "reference" && speechField("reference_audio").value) args.reference_audio = [speechField("reference_audio").value];
  const style = speechField("style_caption").value.trim();
  if (style) args.style_caption = style;
  if (speechField("precision").value) args.precision = speechField("precision").value;
  const seed = speechField("seed").value.trim();
  if (seed !== "") args.seed = Number(seed);
  const title = speechField("title").value.trim();
  if (title) args.title = title;
  return { args, src, f };
}
async function saveVoice(path) {
  const name = (window.prompt(t("speech.voiceNamePrompt"), baseName(path).replace(/\.[^.]+$/, "").slice(0, 60)) || "").trim();
  if (!name) return;
  const job = await queueJob("voices", { action: "save", name, reference_audio: [path] });
  if (job) { showPage("speech"); toast(t("speech.savingVoice", { name })); }
}
async function deleteVoice() {
  const name = $("#speech-voice").value;
  if (!name || !window.confirm(t("speech.confirmDelete", { name }))) return;
  try { await api("/api/voices/delete", { json: { name } }); toast(t("speech.voiceDeleted", { name })); }
  catch (e) { toast(e.message); }
  refreshStatus();
}
function useAsReference(path) {
  showPage("speech");
  speechField("source").value = "reference";
  updateSpeechSource();
  loadSpeechRefs().then(() => {
    if (!speechRefs.some((it) => it.path === path)) {  // older than the newest 200 files
      speechRefs.unshift({ path, file: baseName(path), meta: null, seconds: null });
      renderSpeechRefs();
    }
    $("#speech-ref").value = path;
  });
  $("#speech-consent").focus();
}
function initSpeechForm() {
  const f = speechForm();
  f.addEventListener("change", (e) => {
    if (e.target.name === "source") updateSpeechSource();
    if (e.target.name === "variations") renderSpeechExamples();
    if (e.target.name === "precision") renderSpeechSetup();
  });
  f.addEventListener("input", (e) => { if (e.target.removeAttribute) e.target.removeAttribute("aria-invalid"); });
  f.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) { e.preventDefault(); if (!$("#speech-submit").disabled) f.requestSubmit(); }
  });
  $("#speech-copy-setup").addEventListener("click", () => copyText($("#speech-setup-command").textContent));
  $("#speech-voice-delete").addEventListener("click", deleteVoice);
  f.addEventListener("submit", (e) => {
    e.preventDefault();
    const { args, src } = readSpeechForm();
    clearErrors(f, $("#speech-error"));
    if (!args.text) return speechFail(t("speech.err.text"), "text");
    if (src === "saved" && !args.voice) return speechFail(t("speech.err.noVoice"), "voice");
    if (src === "reference" && !args.reference_audio) return speechFail(t("speech.err.noRef"), "reference_audio");
    if (src === "reference" && !$("#speech-consent").checked) return speechFail(t("speech.err.consent"), "consent");
    queueSpeech(args);
  });
  updateSpeechSource();
}

// Sent as typed; the server validates (a seed of 1.5 is an error, not 1).
const NUMBER_FIELDS = ["duration_seconds", "bpm", "seed", "cfg", "steps", "peak_ceiling_db"];
function readForm() {
  const type = currentType();
  const args = { audio_type: type, prompt: field("prompt").value.trim(), variations: parseInt(field("variations").value, 10) };
  if (type === "sfx") {
    for (const k of ["sound_source", "sound_action", "sound_material", "sound_space"]) {
      const v = field(k).value.trim();
      if (v) args[k] = v;
    }
  }
  for (const k of NUMBER_FIELDS) {
    if (k === "bpm" && type === "sfx") continue;
    const raw = field(k).value.trim();
    if (raw !== "") args[k] = Number(raw);
  }
  const title = field("title").value.trim();
  if (title) args.title = title;
  const neg = field("negative_prompt").value.trim();
  if (neg) args.negative_prompt = neg;
  return args;
}
function fillForm(meta) {
  form().reset();
  const type = TYPES.includes(meta.audio_type) ? meta.audio_type : "music";
  field("audio_type").value = type;
  field("prompt").value = meta.prompt || "";
  const sf = meta.sound_fields || {};
  field("sound_source").value = sf.source || ""; field("sound_action").value = sf.action || "";
  field("sound_material").value = sf.material || ""; field("sound_space").value = sf.space || "";
  field("duration_seconds").value = meta.seconds ?? "";
  field("bpm").value = meta.bpm ?? "";
  field("seed").value = meta.seed ?? "";
  field("cfg").value = meta.cfg != null && meta.cfg !== 1 ? meta.cfg : "";
  field("steps").value = meta.steps != null && meta.steps !== 8 ? meta.steps : "";
  field("negative_prompt").value = meta.negative_prompt || "";
  if (field("cfg").value || field("steps").value || field("negative_prompt").value) $("#advanced").open = true;
  updateTypeUI();
  updateAdvancedDot();
}
function clearErrors(f = form(), box = $("#form-error")) {
  box.hidden = true;
  f.querySelectorAll("[aria-invalid]").forEach((n) => n.removeAttribute("aria-invalid"));
}
// Show an API error next to the form; mark the fields it names.
function showFormError(msg, fields, f = form(), box = $("#form-error"), adv = $("#advanced")) {
  // the server's field messages are English; lead with a translated sentence
  if (fields && fields.some((fe) => f.elements.namedItem(fe.field))) {
    msg = `${t("err.invalidFields")} (${fields.map((fe) => `${fe.field}: ${fe.message}`).join("; ")})`;
  }
  box.textContent = msg; box.hidden = false;
  for (const fe of fields || []) {
    const input = f.elements.namedItem(fe.field);
    const node = input && (input.setAttribute ? input : input[0]);
    if (node && node.setAttribute) {
      node.setAttribute("aria-invalid", "true");
      if (adv && adv.contains(node)) adv.open = true;
    }
  }
}
// Queue a tool call; returns the job or null (the error is shown by onError).
async function queueJob(tool, args, { onError, expectSeconds } = {}) {
  try {
    const job = await api("/api/jobs", { json: { tool, arguments: args } });
    state.jobs.set(job.id, job);
    if (expectSeconds) state.expect.set(job.id, expectSeconds);
    renderJobs();
    pollJobs();
    refreshStatus();
    return job;
  } catch (e) {
    if (onError) onError(e); else toast(e.message);
    return null;
  }
}
async function submitJob(args) {
  clearErrors();
  const hasText = args.prompt || args.sound_source || args.sound_action || args.sound_material || args.sound_space;
  if (!hasText) { showFormError(t("err.emptyPrompt")); $("#prompt").setAttribute("aria-invalid", "true"); $("#prompt").focus(); return null; }
  $("#gen-submit").disabled = true;
  try {
    const secs = args.duration_seconds ?? defaultSeconds(args.audio_type);
    return await queueJob("generate_audio", args, { expectSeconds: secs * (args.variations || 1),
      onError: (e) => showFormError(e.message, e.body && e.body.fields) });
  } finally {
    $("#gen-submit").disabled = false;
  }
}
function initForm() {
  form().addEventListener("change", (e) => {
    if (e.target.name === "audio_type") updateTypeUI();
    if (e.target.name === "variations") updateSubmitLabel();
  });
  form().addEventListener("input", (e) => {
    if (e.target.removeAttribute) e.target.removeAttribute("aria-invalid");
    if (e.target.id === "duration_seconds") updateDurationUI();
    updateAdvancedDot();
  });
  form().addEventListener("submit", (e) => { e.preventDefault(); submitJob(readForm()); });
  form().addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) { e.preventDefault(); form().requestSubmit(); }
  });
  $("#gen-reset").addEventListener("click", () => {
    const saved = [...form().elements].filter((n) => n.name).map((n) => [n, n.type === "radio" || n.type === "checkbox" ? n.checked : n.value]);
    form().reset(); clearErrors(); updateTypeUI(); updateAdvancedDot();
    toast(t("toast.cleared"), { label: t("act.undo"), run: () => {
      for (const [n, v] of saved) { if (n.type === "radio" || n.type === "checkbox") n.checked = v; else n.value = v; }
      updateTypeUI(); updateAdvancedDot();
    } });
  });
  $("#adv-reset").addEventListener("click", () => {
    for (const k of ADV_FIELDS) field(k).value = "";
    updateAdvancedDot();
  });
  $("#unload").addEventListener("click", unloadModel);
  $("#next-tip-ok").addEventListener("click", () => { localStorage.setItem("as.tip.next", "1"); $("#next-tip").hidden = true; });
}

// ── jobs ─────────────────────────────────────────────────────────────────────
function rates() { try { return JSON.parse(localStorage.getItem("as.rates") || "{}"); } catch { return {}; } }
function rateKey(job) { return `${job.tool}:${job.arguments.mode || ""}`; }
// Learn seconds of wall time per second of audio from finished jobs (without model load).
function learnRate(job) {
  const r = job.result;
  if (!r || r.included_model_load || !r.wall_seconds || !r.seconds) return;
  const n = (r.candidates || []).length || 1;
  const all = rates();
  all[rateKey(job)] = r.wall_seconds / (r.seconds * n);
  localStorage.setItem("as.rates", JSON.stringify(all));
}
function estimate(job) {
  const secs = state.expect.get(job.id), rate = rates()[rateKey(job)];
  return secs && rate ? Math.max(1, rate * secs) : null;
}
function jobStateText(job) {
  if (job.status === "queued") return t("jobs.queued", { n: job.position ?? 1 });
  if (job.status === "running") {
    if (job.tool === "generate_song") return t(`song.phase.${job.phase || "checking"}`) + ` · ${fmtTime(job.elapsed)}`;
    if (job.tool !== "process_audio" && !SPEECH_TOOLS.includes(job.tool) && !state.loaded) return t("jobs.loading", { t: fmtTime(job.elapsed) });
    const est = estimate(job);
    return est ? t("jobs.runningEst", { t: fmtTime(job.elapsed), e: fmtTime(est) }) : t("jobs.running", { t: fmtTime(job.elapsed) });
  }
  if (job.status === "done") return t("jobs.done", { t: fmtTime(job.elapsed) });
  if (job.status === "cancelled") return t("jobs.cancelled");
  return t("jobs.error");
}
function promptLabel(a) {
  const parts = [a.prompt, a.sound_source, a.sound_action, a.sound_material, a.sound_space].filter(Boolean);
  return parts.join(", ");
}
function jobTitle(job) {
  const a = job.arguments || {}, r = job.result || {};
  if (job.tool === "process_audio") {
    const preset = state.presets.get(job.id);
    const parts = [preset ? t(`preset.${preset}`) : null, String(a.format || "wav").toUpperCase()].filter(Boolean);
    if (typeof r.seconds === "number") parts.push(fmtLen(r.seconds));
    return parts.join(" · ");
  }
  if (job.tool === "edit_audio") {
    if (a.mode === "inpaint") return t("edit.jobInpaint", { range: `${a.start_seconds}–${a.end_seconds} s` });
    if (a.mode === "continue") return t("edit.jobContinue", { len: a.duration_seconds ? `${a.duration_seconds} s` : "—" });
    return t(`mode.${a.mode}`);
  }
  if (job.tool === "voices") return t("speech.voiceJob", { name: a.name || "" });
  if (job.tool === "generate_speech") {
    if (a.replay_from) return t("speech.replayOf", { file: baseName(a.replay_from) });
    return (a.title && a.title.trim()) || a.text || "—";
  }
  return (a.title && a.title.trim()) || (job.tool === "generate_song" ? a.style : promptLabel(a)) || "—";
}
// Under a titled result: the prompt it was made from.
function jobSubtitle(job) {
  const a = job.arguments || {};
  if (job.tool === "generate_speech" && !a.replay_from) {
    const voice = a.voice || a.voice_caption || (a.reference_audio ? t("speech.src.reference") : "");
    return [a.title && a.title.trim() ? a.text : "", voice, a.style_caption, a.precision].filter(Boolean).join(" · ");
  }
  return job.tool === "generate_audio" && a.title && a.title.trim() ? promptLabel(a) : "";
}
// Full detail for the title tooltip: the prompt, the input, the processing steps.
function jobDetail(job) {
  const a = job.arguments || {}, r = job.result || {};
  return [...new Set([jobTitle(job), a.style || promptLabel(a), a.input_audio && baseName(a.input_audio), r.steps && r.steps.join(" → ")].filter(Boolean))].join("\n");
}
function jobBadge(job) {
  if (job.tool === "process_audio") return t("kind.process");
  if (job.tool === "generate_song") return t("type.song");
  if (SPEECH_TOOLS.includes(job.tool)) return t("type.speech");
  return t(`type.${(job.arguments || {}).audio_type || "music"}`);
}
const LETTERS = "ABCD";
function candidateCard(c, i, job) {
  const file = baseName(c.path), mini = new MiniWave(file, c.seconds ?? job.result.seconds, Math.round(job.finished || 0));
  const many = job.result.candidates.length > 1 || job.tool === "edit_audio";
  const exported = job.tool === "process_audio";
  if (job.tool === "generate_speech") {
    return el("div", { class: "cand", dataset: { index: i } },
      el("div", { class: "cand-head", title: c.seed != null ? t("cand.seed", { seed: c.seed }) : null },
        el("strong", { text: job.result.candidates.length > 1 ? t("cand.label", { n: LETTERS[i] || i + 1 }) : t("cand.single") }),
        many ? el("kbd", { text: String(i + 1) }) : null),
      mini.node,
      el("div", { class: "cand-actions" },
        el("button", { class: "btn btn-sm", type: "button", text: t("act.export"), onclick: () => openEditor(file, { task: "export" }) }),
        el("button", { class: "btn btn-sm btn-quiet", type: "button", text: t("act.saveVoice"), onclick: () => saveVoice(c.path) }),
        moreMenu([
          [t("act.downloadWav"), () => download(file)],
          [t("act.regen"), () => queueSpeech({ replay_from: c.path }).then((j) => { if (j) toast(t("toast.regenQueued")); })],
          [t("act.copyPath"), () => copyText(c.path)],
          c.seed != null ? [t("act.useSeed", { seed: c.seed }), () => {
            speechField("seed").value = c.seed; $("#speech-advanced").open = true; showPage("speech");
            toast(t("toast.seedSet", { seed: c.seed }));
          }] : null,
        ])));
  }
  return el("div", { class: "cand", dataset: { index: i } },
    el("div", { class: "cand-head", title: c.seed != null ? t("cand.seed", { seed: c.seed }) : null },
      el("strong", { text: job.result.candidates.length > 1 ? t("cand.label", { n: LETTERS[i] || i + 1 }) : t("cand.single") }),
      many ? el("kbd", { text: String(i + 1) }) : null),
    mini.node,
    el("div", { class: "cand-actions" },
      exported
        ? el("a", { class: "btn btn-sm", href: audioUrl(file, true), download: file, text: t("act.download") })
        : el("button", { class: "btn btn-sm", type: "button", text: t("act.edit"), onclick: () => openEditor(file, { task: "ai" }) }),
      exported
        ? el("button", { class: "btn btn-sm btn-quiet", type: "button", text: t("act.edit"), onclick: () => openEditor(file, { task: "ai" }) })
        : el("button", { class: "btn btn-sm btn-quiet", type: "button", text: t("act.export"), onclick: () => openEditor(file, { task: "export" }) }),
      moreMenu([
        exported ? null : [t("act.downloadWav"), () => download(file)],
        [t("act.copyPath"), () => copyText(c.path)],
        job.tool === "generate_audio" && c.seed != null ? [t("act.useSeed", { seed: c.seed }), () => {
          field("seed").value = c.seed; $("#advanced").open = true; updateAdvancedDot(); showPage("generate");
          toast(t("toast.seedSet", { seed: c.seed }));
        }] : null,
      ])));
}
// The sound an AI edit started from, to compare against (key 0).
function originalCard(job) {
  const file = baseName(job.arguments.input_audio || "");
  const secs = file === Editor.file ? Editor.seconds : 0;
  const mini = new MiniWave(file, secs, Editor.item && file === Editor.file ? Math.round(Editor.item.mtime) : 0);
  return el("div", { class: "orig" },
    el("div", { class: "cand-head" }, el("strong", { text: t("cand.original") }), el("kbd", { text: "0" })),
    mini.node);
}
function resultCandidates(job) {
  const r = job.result || {};
  if (Array.isArray(r.candidates)) return r.candidates;
  if (r.path) return [{ path: r.path, seconds: r.seconds }];  // process_audio: one file
  return [];
}
function jobCard(job) {
  const active = job.status === "queued" || job.status === "running";
  const head = el("div", { class: "job-head" },
    el("span", { class: "badge", text: jobBadge(job) }),
    el("div", { class: "job-text", title: jobDetail(job) },
      el("span", { class: "job-prompt", text: jobTitle(job) }),
      jobSubtitle(job) ? el("span", { class: "job-sub", text: jobSubtitle(job) }) : null),
    el("span", { class: "job-state" }, active ? el("span", { class: "spinner", "aria-hidden": "true" }) : null,
      el("span", { class: "job-state-text", text: jobStateText(job) })));
  const card = el("article", { class: "panel job", dataset: { status: job.status, id: job.id, tool: job.tool }, onkeydown: (e) => abKeys(e, card) }, head);
  if (job.status === "queued" || job.status === "running" && job.tool === "generate_song") {
    head.append(el("button", { class: "btn btn-sm btn-quiet", type: "button", text: t("act.cancel"), onclick: () => cancelJob(job) }));
  }
  if (job.status === "running") card.append(el("div", { class: "progress", "aria-hidden": "true" }, el("div")));
  if (job.tool === "generate_song") {
    card.append(el("p", { class: "muted small song-selection" }));
    updateSongSelection(card, job);
  }
  if (job.status === "error") card.append(el("p", { class: "job-error", text: job.error || "" }));
  if (job.status === "done" && job.tool === "voices") {
    card.append(el("p", { class: "muted small", text: t("speech.voiceSaved", { name: job.result?.name || job.arguments.name }) }));
  } else if (job.status === "done") {
    const cands = resultCandidates(job);
    const orig = job.tool === "edit_audio" && job.arguments.input_audio ? originalCard(job) : null;
    if (job.result && job.result.candidates) {
      card.append(el("div", { class: "candidates" }, orig, cands.map((c, i) => candidateCard(c, i, job))));
    } else {
      card.append(el("div", { class: "candidates" }, cands.map((c) => candidateCard(c, 0, { ...job, result: { candidates: [c] } }))));
    }
    const foot = el("div", { class: "job-foot" });
    if (orig) foot.append(el("span", { class: "muted small", text: t("cand.abHintOrig") }));
    else if (cands.length > 1) foot.append(el("span", { class: "muted small", text: t("cand.abHint") }));
    if (job.tool === "generate_audio") {
      foot.append(el("div", { class: "foot-actions" },
        el("button", { class: "btn btn-sm", type: "button", text: t("act.moreLike"), onclick: () => moreLikeThis(job) }),
        el("button", { class: "btn btn-sm btn-quiet", type: "button", text: t("act.reuse"), onclick: () => reuseSettings(job) })));
    }
    if (job.tool === "generate_speech" && !job.arguments.replay_from) {
      foot.append(el("button", { class: "btn btn-sm", type: "button", text: t("speech.more"), onclick: () => {
        const args = { ...job.arguments };
        delete args.seed; delete args.title;
        queueSpeech(args).then((j) => { if (j) toast(t("toast.moreQueued")); });
      } }));
    }
    if (job.tool === "generate_song" && job.result?.replay_from) {
      foot.append(el("button", { class: "btn btn-sm", type: "button", text: t("act.regen"),
        onclick: () => queueSong({ replay_from: job.result.replay_from }) }));
    }
    if (foot.children.length) card.append(foot);
  }
  return card;
}
function updateSongSelection(card, job) {
  const line = card.querySelector(".song-selection");
  if (!line) return;
  const s = job.selection;
  const output = job.result?.end_reason === "duration_limit" ? t("song.limit") : "";
  line.textContent = s ? [`${s.model} · ${s.quantization}`, t("song.eta", { time: fmtTime(s.eta_seconds) }),
    ...s.reasons, output].filter(Boolean).join(" · ") : "";
  line.hidden = !line.textContent;
}
function updateProgress(card, job) {
  const bar = card.querySelector(".progress > div"), est = estimate(job);
  if (!bar) return;
  if (est && state.loaded) {
    bar.parentElement.classList.add("determinate");
    bar.style.width = `${Math.min(95, (job.elapsed / est) * 100)}%`;
  } else {
    bar.parentElement.classList.remove("determinate");
    bar.style.width = "";
  }
}
// 1–4 (or A–D) play candidate N of this card from the same position, 0 the
// original of an AI edit; ↑/↓ step.
function abKeys(e, card) {
  if (typing(e) || e.metaKey || e.ctrlKey || e.altKey) return;
  const minis = [...card.querySelectorAll(".mini-wave")].map((n) => n.mini);
  if (minis.length < 2) return;
  const hasOrig = !!card.querySelector(".orig .mini-wave");
  let i = "1234".indexOf(e.key);
  if (i < 0) i = "abcd".indexOf(e.key.toLowerCase());
  if (i >= 0 && hasOrig) i += 1;
  if (e.key === "0" && hasOrig) i = 0;
  const cur = minis.indexOf(Player.owner);
  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    i = ((cur < 0 ? 0 : cur) + (e.key === "ArrowDown" ? 1 : minis.length - 1)) % minis.length;
  }
  if (i < 0 || i >= minis.length) return;
  e.preventDefault();
  const at = cur >= 0 ? Player.audio.currentTime : 0;
  Player.play(minis[i], at);
  minis[i].track.focus();
}
async function cancelJob(job) {
  try { state.jobs.set(job.id, await api(`/api/jobs/${job.id}/cancel`, { json: {} })); }
  catch (e) { toast(e.message); }
  renderJobs();
}
// Put a result's settings back in the form, without its seed (a new take).
function reuseSettings(job) {
  const a = job.arguments || {};
  fillForm({ audio_type: a.audio_type, prompt: a.prompt, seconds: a.duration_seconds, bpm: a.bpm, cfg: a.cfg, steps: a.steps,
    negative_prompt: a.negative_prompt,
    sound_fields: { source: a.sound_source, action: a.sound_action, material: a.sound_material, space: a.sound_space } });
  window.scrollTo({ top: 0 });
  $("#prompt").focus();
}
function moreLikeThis(job) {
  const args = { ...job.arguments };
  delete args.seed;  // new random seeds
  delete args.title;
  submitJob(args).then((j) => { if (j) toast(t("toast.moreQueued")); });
}
// Generate-page jobs go to Results; edit/process jobs to the editor of their input.
function renderJobList(box, list) {
  const existing = new Map([...box.children].map((n) => [n.dataset.id, n]));
  const nodes = list.map((job) => {
    const old = existing.get(job.id);
    if (old && old.dataset.status === job.status && old.dataset.lang === state.lang) {
      const st = old.querySelector(".job-state-text");
      if (st) st.textContent = jobStateText(job);
      updateProgress(old, job);
      updateSongSelection(old, job);
      return old;
    }
    const card = jobCard(job);
    card.dataset.lang = state.lang;
    updateProgress(card, job);
    return card;
  });
  const keep = new Set(nodes);
  for (const old of existing.values()) if (!keep.has(old)) disposeMinis(old);
  nodes.forEach((n, i) => { if (box.children[i] !== n) box.insertBefore(n, box.children[i] || null); });
  while (box.children.length > nodes.length) box.lastChild.remove();
}
function renderJobs() {
  const list = [...state.jobs.values()].sort((x, y) => y.created - x.created);
  const gen = list.filter((j) => j.tool === "generate_audio");
  const songs = list.filter((j) => j.tool === "generate_song");
  const speech = list.filter((j) => SPEECH_TOOLS.includes(j.tool));
  renderJobList($("#speech-jobs"), speech);
  $("#speech-empty").hidden = speech.length > 0;
  renderJobList($("#song-jobs"), songs);
  $("#song-empty").hidden = songs.length > 0;
  renderJobList($("#jobs"), gen);
  $("#jobs-empty").hidden = gen.length > 0;
  // once: what to do with a finished result
  $("#next-tip").hidden = !gen.some((j) => j.status === "done") || localStorage.getItem("as.tip.next") === "1";
  Editor.renderJobs(list.filter((j) => j.tool === "edit_audio" || j.tool === "process_audio"));
}
let unseen = 0;
function noteFinished() {
  if (!document.hidden) return;
  unseen++;
  document.title = `(${unseen}) Audio Studio`;
}
document.addEventListener("visibilitychange", () => { if (!document.hidden) { unseen = 0; document.title = "Audio Studio"; } });
async function pollJobs() {
  if (state.polling) return;
  state.polling = true;
  try {
    while ([...state.jobs.values()].some((j) => j.status === "queued" || j.status === "running")) {
      let finished = false;
      try {
        const waiting = [...state.jobs.values()].filter((j) => j.status === "queued" || j.status === "running");
        const asked = new Set(waiting.map((j) => j.id));
        const r = await api(`/api/jobs?ids=${[...asked].join(",")}`);
        state.loaded = r.loaded;
        const seen = new Set();
        for (const j of r.items) {
          const prev = state.jobs.get(j.id);
          if (prev && prev.status !== j.status && (j.status === "done" || j.status === "error")) {
            finished = true;
            if (j.status === "done") { learnRate(j); noteFinished(); }
            if (j.tool === "edit_audio" || j.tool === "process_audio") Editor.jobFinished(j);
          }
          if (prev || j.status === "queued" || j.status === "running") state.jobs.set(j.id, j);
          seen.add(j.id);
        }
        // The server restarted and forgot these: stop waiting for them. Only jobs
        // this request asked about (one queued meanwhile is not in the answer).
        for (const j of state.jobs.values()) {
          if (asked.has(j.id) && !seen.has(j.id) && (j.status === "queued" || j.status === "running")) {
            state.jobs.set(j.id, { ...j, status: "error", position: null, error: t("jobs.lost") });
          }
        }
        renderJobs();
      } catch { /* server restarting: keep trying */ }
      if (finished) {
        refreshStatus();
        if (!$("#page-library").hidden) loadLibrary(true);
        if (speechSource() === "reference") loadSpeechRefs();  // new results can be references
      }
      await new Promise((r) => setTimeout(r, 800));
    }
  } finally {
    state.polling = false;
    refreshStatus();
  }
}
async function restoreJobs() {
  try {
    const r = await api("/api/jobs");
    state.loaded = r.loaded;
    // After a reload show the latest few jobs plus anything still waiting.
    r.items.forEach((j, i) => { if (i < RESTORE_JOBS || j.status === "queued" || j.status === "running") state.jobs.set(j.id, j); });
    renderJobs();
    pollJobs();
  } catch { /* offline */ }
}

// ── library ──────────────────────────────────────────────────────────────────
function metaRows(item) {
  const m = item.meta;
  if (!m) return [[t("meta.path"), item.path], ["", t("meta.noSidecar")]];
  const sf = m.sound_fields && Object.values(m.sound_fields).filter(Boolean).join(" / ");
  const rows = [
    [t("meta.kind"), kindLabel(m)],
    [t("meta.type"), m.audio_type && t(`type.${m.audio_type}`)],
    [t("meta.prompt"), m.prompt], [t("meta.sound"), sf],
    [t("meta.text"), m.text], [t("meta.voice"), m.voice], [t("meta.voiceCaption"), m.voice_caption],
    [t("meta.reference"), Array.isArray(m.reference_audio) ? m.reference_audio.map(baseName).join(", ") : null],
    [t("meta.styleCaption"), m.style_caption], [t("meta.precision"), m.precision && precisionLabel(m.precision)], [t("meta.promptUsed"), m.prompt_used],
    [t("meta.idea"), m.original_idea],
    [t("meta.seconds"), fmtLen(typeof m.seconds === "number" ? m.seconds : item.seconds)],
    [t("meta.bpm"), m.bpm], [t("meta.seed"), m.seed], [t("meta.cfg"), m.cfg], [t("meta.steps"), m.steps],
    [t("meta.strength"), m.strength], [t("meta.region"), Array.isArray(m.region) ? m.region.map((x) => `${x}s`).join(" – ") : null],
    [t("meta.negative"), m.negative_prompt],
    [t("meta.stepsDone"), Array.isArray(m.steps) ? m.steps.join(" → ") : null],
    [t("meta.format"), m.kind === "process" ? `${String(m.format || "").toUpperCase()} · ${m.sample_rate} Hz · ${m.channels === 1 ? t("edit.mono") : t("edit.stereo")}` : null],
    [t("meta.loudness"), m.output_lufs != null ? `${m.output_lufs} LUFS` : null],
    [t("meta.peak"), m.peak_dbfs != null ? `${m.peak_dbfs} dBFS` : null],
    [t("meta.model"), m.model ? `${m.model} (${m.backend})` : null],
    [t("meta.input"), m.input_audio], [t("meta.created"), m.created], [t("meta.path"), item.path],
  ];
  return rows.filter(([, v]) => v !== null && v !== undefined && v !== "" && !(Array.isArray(v)));
}
function kindLabel(m) {
  const kind = String(m.kind || "");
  if (kind.startsWith("edit")) return `${t("kind.edit")} · ${t(`mode.${kind.split(":")[1]}`)}`;
  return I18N.en[`kind.${kind}`] ? t(`kind.${kind}`) : kind;
}
function regenerate(item) {
  const m = item.meta;
  if (m.kind === "song") {
    showPage("songs");
    queueSong({ replay_from: item.path });
    return;
  }
  if (m.kind === "speech") {
    showPage("speech");
    queueSpeech({ replay_from: item.path }).then((job) => { if (job) toast(t("toast.regenQueued")); });
    return;
  }
  fillForm(m);
  showPage("generate");
  const args = readForm();
  args.variations = 1;
  args.seed = m.seed;
  if (m.title) args.title = m.title;
  submitJob(args).then((job) => { if (job) toast(t("toast.regenQueued")); });
}
function libraryItem(item) {
  const m = item.meta || {};
  // what the sound is (title or prompt), not its long generated file name
  const prompt = promptLabel({ prompt: m.prompt, ...prefixSound(m.sound_fields) }) || (m.source && m.source.prompt) || "";
  const title = m.title || prompt || (m.kind === "speech" ? m.text : "") || item.file;
  // The form has no "raw" type, so only these can be regenerated faithfully.
  const canRegen = m.kind === "song" || m.kind === "speech" && m.seed != null || m.kind === "generate" && m.seed != null && TYPES.includes(m.audio_type);
  const details = el("dl", { class: "item-details", hidden: true },
    metaRows(item).flatMap(([k, v]) => [el("dt", { text: k }), el("dd", { text: String(v) })]));
  const toggle = el("button", { class: "btn btn-sm btn-quiet", type: "button", "aria-expanded": "false", text: t("act.details") });
  toggle.addEventListener("click", () => {
    details.hidden = !details.hidden;
    toggle.setAttribute("aria-expanded", String(!details.hidden));
    toggle.textContent = details.hidden ? t("act.details") : t("act.hideDetails");
  });
  const kind = String(m.kind || "");
  const badges = [m.audio_type ? t(`type.${m.audio_type}`) : m.kind === "speech" ? t("type.speech") : null,
    kind.startsWith("edit") ? t(`mode.${kind.split(":")[1]}`) : kind === "process" ? t("kind.process") : null,
    kind === "process" || !m.kind ? item.format.toUpperCase() : null].filter(Boolean);
  const mini = new MiniWave(item.file, item.seconds, Math.round(item.mtime));
  return el("article", { class: "panel item" },
    el("div", { class: "item-main" },
      el("div", { class: "item-title", title: title, text: title }),
      el("div", { class: "item-meta" },
        badges.map((b) => el("span", { class: "badge", text: b })),
        el("span", { text: fmtDate(item.mtime) })),
      el("div", { class: "item-file", title: item.path, text: item.file })),
    el("div", { class: "item-side" },
      mini.node,
      el("div", { class: "item-actions" },
        kind === "speech" ? null : el("button", { class: "btn btn-sm", type: "button", text: t("act.edit"), onclick: () => openEditor(item.file, { task: "ai" }) }),
        kind === "speech"
          ? el("button", { class: "btn btn-sm", type: "button", text: t("act.export"), onclick: () => openEditor(item.file, { task: "export" }) })
          : kind === "process"
          ? el("a", { class: "btn btn-sm btn-quiet", href: audioUrl(item.file, true), download: item.file, text: t("act.download") })
          : el("button", { class: "btn btn-sm btn-quiet", type: "button", text: t("act.export"), onclick: () => openEditor(item.file, { task: "export" }) }),
        toggle,
        moreMenu([
          kind === "process" ? null : [t("act.download"), () => download(item.file)],
          canRegen ? [t("act.regen"), () => regenerate(item)] : null,
          kind === "speech" ? [t("act.saveVoice"), () => saveVoice(item.path)] : null,
          kind === "speech" ? [t("act.useReference"), () => useAsReference(item.path)] : null,
          [t("act.copyPath"), () => copyText(item.path)],
        ]))),
    details);
}
function prefixSound(sf) {
  sf = sf || {};
  return { sound_source: sf.source, sound_action: sf.action, sound_material: sf.material, sound_space: sf.space };
}
function renderLibrary() {
  const box = $("#library"), L = state.lib;
  disposeMinis(box);
  box.replaceChildren(...L.items.map(libraryItem));
  $("#lib-count").textContent = t("lib.count", { n: L.total });
  $("#lib-empty").hidden = L.items.length > 0;
  const filtered = L.query || L.kind;
  $("#lib-empty-text").textContent = L.query ? t("lib.noMatch", { q: L.query }) : L.kind ? t("lib.noKind") : t("lib.empty");
  $("#lib-empty-btn").textContent = filtered ? t("lib.clearSearch") : t("lib.generateFirst");
  $("#lib-more").hidden = L.items.length >= L.total;
}
let libSeq = 0;
async function loadLibrary(reset) {
  const L = state.lib, seq = ++libSeq;
  const offset = reset ? 0 : L.items.length;
  try {
    const r = await api(`/api/library?q=${encodeURIComponent(L.query)}&kind=${L.kind}&offset=${offset}&limit=${PAGE}`);
    if (seq !== libSeq) return;  // a newer search finished first
    L.items = reset ? r.items : L.items.concat(r.items);
    L.total = r.total;
  } catch (e) {
    if (seq !== libSeq) return;
    L.items = []; L.total = 0;
    toast(e.message);
  }
  renderLibrary();
}
// Type filter chips above the library list.
const LIB_KINDS = ["", "music", "instrument", "sfx", "song", "speech", "edit", "process"];
function renderKinds() {
  replaceKeepFocus($("#lib-kinds"), ...LIB_KINDS.map((k) => el("button", { type: "button", class: "chip",
    "aria-pressed": String(state.lib.kind === k), text: t(`lib.kind.${k || "all"}`),
    onclick: () => { state.lib.kind = k; renderKinds(); loadLibrary(true); } })));
}
function initLibrary() {
  let timer;
  $("#lib-search").addEventListener("input", (e) => {
    clearTimeout(timer);
    timer = setTimeout(() => { state.lib.query = e.target.value.trim(); loadLibrary(true); }, 200);
  });
  $("#lib-refresh").addEventListener("click", () => loadLibrary(true));
  $("#lib-more").addEventListener("click", () => loadLibrary(false));
  $("#lib-empty-btn").addEventListener("click", () => {
    if (state.lib.query || state.lib.kind) {
      $("#lib-search").value = ""; state.lib.query = ""; state.lib.kind = ""; renderKinds(); loadLibrary(true);
    }
    else { showPage("generate"); $("#prompt").focus(); }
  });
}

// Description boxes grow with their text (up to 40% of the window) so a long
// prompt is never cut off. Values are also set from code (examples, reuse,
// opening a sound), so the value setter refits too; a width change (window,
// a page becoming visible) refits through the ResizeObserver.
function fitTextarea(ta) {
  if (!ta.offsetWidth) return;  // hidden: refit when it gets a width
  const cs = getComputedStyle(ta);
  ta.style.height = "auto";
  const h = ta.scrollHeight + parseFloat(cs.borderTopWidth) + parseFloat(cs.borderBottomWidth);
  ta.style.height = `${Math.ceil(Math.min(h, window.innerHeight * 0.4))}px`;
}
function initAutoGrow() {
  const value = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, "value");
  const widths = new WeakMap();
  const ro = new ResizeObserver((entries) => {
    for (const { target } of entries) {
      if (widths.get(target) === target.offsetWidth) continue;  // our own height change
      widths.set(target, target.offsetWidth);
      fitTextarea(target);
    }
  });
  for (const ta of document.querySelectorAll("textarea")) {
    Object.defineProperty(ta, "value", {
      configurable: true, get() { return value.get.call(this); },
      set(v) { value.set.call(this, v); fitTextarea(this); },
    });
    ta.addEventListener("input", () => fitTextarea(ta));
    ta.form && ta.form.addEventListener("reset", () => setTimeout(() => fitTextarea(ta)));
    ro.observe(ta);
  }
  document.fonts.ready.then(() => document.querySelectorAll("textarea").forEach(fitTextarea));
}

// ── boot ─────────────────────────────────────────────────────────────────────
initAutoGrow();
Player.init();
initSettings();
initForm();
initSongForm();
initSpeechForm();
initLibrary();
Editor.init();
applyI18n();
initTabs();
refreshStatus();
restoreJobs();
setInterval(refreshStatus, 5000);
