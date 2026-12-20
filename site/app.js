"use strict";
const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
const escapeHTML = value => String(value ?? "").replace(/[&<>"']/g, c =>
  ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" })[c]);
const e = escapeHTML;
const fmt = n => n.toLocaleString("en-US");
const paths = {
  bookmark:"M6 4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v17l-6-4-6 4Z",
  plus:"M12 5v14M5 12h14", close:"M5 5l14 14M5 19 19 5",
  external:"M6 18 18 6M6 6h12v12", back:"M20 12H4l7-7m-7 7 7 7",
  arrow:"M4 12h16l-7-7m7 7-7 7", search:"M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Zm-2 5 6 6",
  flask:"M9 3h6m-5 0v7l-6 9q-1 2 2 2h12q3 0 2-2l-6-9V3M7 15h10",
  link:"M9 15l6-6m-4-2 2-2a4.3 4.3 0 1 1 6 6l-3 3m-8-4-3 3a4.3 4.3 0 1 0 6 6l2-2",
  book:"M12 6C8 4 6 4 2 4v15q5-1 10 1 5-2 10-1V4c-4 0-6 0-10 2v14",
  moon:"M21 13a9 9 0 0 1-10-10 9 9 0 1 0 10 10Z",
  sun:"M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0ZM12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1",
};
const icon = key => `<svg viewBox="0 0 24 24" aria-hidden="true" class="i"><path d="${paths[key]}"/></svg>`;
$$("[data-icon]").forEach(el => el.outerHTML = icon(el.dataset.icon));
const option = (value, text) => `<option value="${e(value)}">${e(text)}</option>`;
const options = (label, entries) => option("",label) + entries.map(v => option(v,v)).join("");
const statusNames = { revived:"Revived", motion:"In motion", watch:"Watchlist", stalled:"Stalled" };
const dialog = $("dialog");
const data = window.THREADLINE_DATA;
const first = ["phantom-captions","purpleair-drift","sand-tracking"];
const priority = item => first.includes(item.id) ? first.indexOf(item.id) : first.length;
const board = Catalog.byTitle(Catalog.unique(data.briefs, b => Catalog.identity(b.id)))
  .sort((a,b) => priority(a) - priority(b));
const filters = $("#filters").elements;
let cases = data.cases.map(Catalog.normalize);
let byId = new Map(cases.map(c => [c.id,c]));
let research = Catalog.research(data.signals);
let full = !data.meta?.full_data;
let pending, failed = false;
let view, query = "", targetField = "", limit = 24, lastFocus;

// Keeping the slim index separate makes deep links and the main board usable
// before the much larger archive arrives. A failed request can be retried.
function loadArchive() {
  if (full || pending || failed) return;
  pending = document.createElement("script");
  pending.src = data.meta.full_data;
  pending.onload = () => finishLoad(window.THREADLINE_CASES_FULL);
  pending.onerror = () => finishLoad(null);
  document.head.append(pending);
}
function finishLoad(rows) {
  pending?.remove();
  pending = null;
  if (rows?.length && rows.length === data.meta.totals.cases) {
    replaceCases(rows);
  } else {
    failed = true;
  }
  refreshArchive();
}
function replaceCases(rows) {
  cases = rows.map(Catalog.normalize);
  byId = new Map(cases.map(c => [c.id,c]));
  full = true;
  failed = false;
}
function refreshArchive() {
  if (view === "cases" || view === "feed") renderRecords();
  if (view === "saved") renderSaved();
  if (view === "board" && query) renderBoard();
  if (dialog.open && $("article [data-loading]")) renderDetail();
}
const progress = () => `<div class="empty" data-loading>${failed ?
  'The full archive could not load. <button class="text" data-retry>Retry</button>' :
  "Loading the full archive…"}</div>`;

async function apiPages(endpoint) {
  const items = [];
  for (let page = 1; ; page++) {
    const response = await fetch(`${window.THREADLINE_API_BASE.replace(/\/$/, "")}/${endpoint}?page=${page}&per_page=200`,
      { signal: AbortSignal.timeout(12000) });
    if (!response.ok) throw Error("Unavailable");
    const payload = await response.json();
    items.push(...payload.items);
    if (page >= payload.pages) {
      if (items.length !== payload.total) throw Error("Incomplete response");
      return items;
    }
  }
}
async function syncAPI() {
  try {
    const [rows, signals] = await Promise.all([apiPages("cases"), apiPages("signals")]);
    if (!rows.length) throw Error("Empty catalog");
    if (pending) {
      pending.onload = pending.onerror = null;
      pending.remove();
      pending = null;
    }
    replaceCases(rows);
    research = Catalog.research(signals);
    refreshArchive();
  } catch {
    $("#notice").textContent = "API unavailable. Using the bundled archive.";
  }
}

// Local storage is optional. Never claim persistence when it is unavailable.
function read(key) {
  try { return localStorage.getItem(key); } catch { return null; }
}
function write(key, value) {
  try { localStorage.setItem(key,value); }
  catch { $("#notice").textContent = "Storage unavailable. Changes will be lost on reload; export your notes."; }
}
const storeKey = "threadline-workspace-v1";
function loadWorkspace() {
  try {
    const state = JSON.parse(read(storeKey));
    if (state && Array.isArray(state.saved) && Array.isArray(state.drafts) && state.notes) return state;
  } catch { /* Malformed local data is not a reason to break the board. */ }
  return { saved: [], drafts: [], notes: {} };
}
const workspace = loadWorkspace();
const persist = () => write(storeKey, JSON.stringify(workspace));
let toastTimer;
function notify(text) {
  const toast = $("#toast");
  (dialog.open ? dialog : document.body).append(toast);
  toast.hidden = false;
  toast.textContent = text;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.hidden = true, 3000);
}
const darkMode = matchMedia("(prefers-color-scheme: dark)");
function theme() {
  const pref = read("threadline-theme") || "system";
  const dark = pref === "dark" || (pref === "system" && darkMode.matches);
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  const next = pref === "system" ? (dark ? "light" : "dark") : "system";
  const control = $("#theme");
  control.innerHTML = icon(dark ? "sun" : "moon");
  control.title = `Theme: ${pref}. Switch to ${next}`;
  control.setAttribute("aria-label",control.title);
  control.onclick = () => { write("threadline-theme",next); theme(); };
}
theme();
darkMode.addEventListener("change", theme);

// Links from the corpus are text unless they parse as ordinary web URLs.
function external(src, title = src?.title) {
  return src ? `<a href="${e(src.url)}" class="out" target="_blank" rel="noopener noreferrer">${e(title)} ${icon("external")}</a>` : e(title);
}
function prose(text) {
  const pieces = String(text || "").split(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/gi);
  let html = e(pieces[0]);
  for (let i=1; i<pieces.length; i+=3) html += external(Catalog.source({ url:pieces[i+1] }), pieces[i]) + e(pieces[i+2]);
  return html;
}
const section = (heading, text) => text ? `<h3>${e(heading)}</h3><p>${prose(text)}</p>` : "";
const route = (type,id) => `#${type}=${encodeURIComponent(id)}`;
const detailLink = (type,id,label) => `<a class="related" href="${route(type,id)}">${e(label)} ${icon("arrow")}</a>`;
const caseLink = c => detailLink("case",c.id,c.title);
function bookmark(key) {
  const active = workspace.saved.includes(key);
  return `<button class="mark icon" data-save="${e(key)}" aria-pressed="${active}" aria-label="${active ? "Remove from" : "Save to"} workspace" title="${active ? "Unsave" : "Save"}">${icon("bookmark")}</button>`;
}
function artwork(brief) {
  const text = `${brief.id} ${brief.title}`.toLowerCase();
  if (/speaker|diari/.test(text)) return "neural";
  if (/whisper|caption|transcri/.test(text)) return "sound";
  if (/air|smoke|sensor/.test(text)) return "smoke";
  if (/drone|mars|sand|ingenuity/.test(text)) return "drone";
  if (/charg|ev\b/.test(text)) return "transport";
  if (/solar|panel/.test(text)) return "energy";
  return "computing";
}
function card(b, saved = false) {
  const refs = Catalog.sources([...b.sources,b.transfer.source]);
  return `<div class="card">
    <img src="art/${artwork(b)}.webp" alt="">
    ${bookmark(route("problem",b.id))}
    <div class="body">
      <div class="kicker">${e(b.field)}</div>
      <h3><a href="${route("problem",b.id)}">${e(b.title)}</a></h3>
      <p class="borrow">${icon("link")} ${e(b.transfer.example)}</p>
      ${saved && workspace.notes[route("problem", b.id)] ? `<p class="preview">${e(workspace.notes[route("problem", b.id)])}</p>` : ""}
      <div class="meta">${icon("book")}${refs.length} sources <span>View brief ${icon("arrow")}</span></div>
    </div></div>`;
}
function matchedBrief(b) {
  return `<div class="panel match">
    <div class="bar"><div class="kicker">${e(b.field)} ${icon("arrow")} ${e(b.transfer.field)}</div>
      ${bookmark(route("problem",b.id))}</div>
    <h2>${e(b.title)}</h2>${section(b.transfer.example,b.transfer.borrow)}
    ${section("What could go wrong",b.transfer.limit)}
    ${detailLink("problem",b.id,"Check the evidence and plan a test")}</div>`;
}
function renderBoard() {
  const field = $("#field").value;
  const matches = Catalog.rank(board.filter(b => !field || b.field === field),query);
  $("#board-title").textContent = query ? "Possible connections" : "Open problems";
  $("#reset").hidden = !(field || query);
  let html = "";
  if (query) {
    html += `<p class="query">For “${e(query)}” · <button class="text" data-add>Save as my problem</button></p>`;
    if (!full) loadArchive();
  }
  if (query && matches.length) html += matches.map(matchedBrief).join("");
  else if (matches.length) html += `<div class="grid">${matches.map(b => card(b)).join("")}</div>`;
  if (query) {
    const ideas = full ? Catalog.analogies(cases,query,targetField || field) : [];
    if (!full) html += progress();
    else if (ideas.length) {
      html += `<h2>Analogies from the archive</h2><p>Shared constraints, not validated solutions. Check the assumptions against your system.</p>`;
      for (const why of new Set(ideas.map(c => c.why))) {
        const group = ideas.filter(c => c.why === why);
        html += `<div class="panel">${section("Shared mechanism",why)}
          ${group.map(c => `<div class="lead"><div class="kicker">${e(c.from)} · ${c.source_url ? "Case source linked" : "Unsourced case"}</div>
            ${caseLink(c)}<p>${prose(c.unlock)}</p></div>`).join("")}
          ${section("A check before you borrow it",group[0].test)}</div>`;
      }
    } else if (!matches.length) html += `<div class="empty">No defensible connection found. Try a specific constraint, such as “batteries are too heavy”, or <a href="#cases">browse the archive</a>.</div>`;
  }
  $("#results").innerHTML = html;
}
function find(queryText,field = "") {
  query = queryText.trim();
  targetField = field;
  $("#field").value = "";
  $("#query").value = query;
  renderBoard();
}
$("#match").onsubmit = ev => { ev.preventDefault(); find($("#query").value); };
$("#query").oninput = ev => { if (!ev.target.value) find(""); };
$("#field").onchange = () => { targetField = ""; renderBoard(); };
$("#reset").onclick = () => find("");
$("#field").innerHTML = options("All fields",[...new Set(board.map(b => b.field))]);
filters.from.innerHTML = options("Problem field",data.fields);
filters.to.innerHTML = options("Contributing field",data.fields);
filters.status.innerHTML = option("","Any status") + Object.entries(statusNames).map(([k,v]) => option(k,v)).join("");
filters.blocker.innerHTML = options("All bottlenecks", [...new Set([...Object.keys(data.caps),...cases.map(c => c.blockerType),"Technical barrier"])].filter(Boolean).sort());
function caseRow(c) {
  return `<div class="record"><div><small>${e(c.from)} ${c.unlocks.length ? " → " + e(c.unlocks.join(", ")) : ""}</small>
    <h3><a href="${route("case",c.id)}">${e(c.title)}</a></h3>
    <p>${e(c.blockerType)} · ${e(statusNames[c.status] || c.status)}${c.source_url ? " · Source linked" : ""}</p></div>
    ${bookmark(route("case",c.id))}</div>`;
}
function linkedCases(paper) {
  return Catalog.byTitle([...paper.cases.keys()].map(id => byId.get(id)).filter(Boolean));
}
function renderRecords() {
  const papers = view === "feed";
  $("#facets").hidden = papers;
  $$(".tabs a").forEach(a => a.classList.toggle("current",a.hash === "#" + view));
  const records = $("#records");
  const filter = Object.fromEntries(new FormData($("#filters")));
  let items, total;
  if (papers) {
    const q = filter.q.toLowerCase().trim();
    items = research.papers.filter(p => [p.title,p.id,...linkedCases(p).map(c => c.title)]
      .join(" ").toLowerCase().includes(q)).sort((a,b) => b.cases.size-a.cases.size);
  } else {
    if (!full) {
      loadArchive();
      records.innerHTML = progress();
      return;
    }
    ({items,total} = Catalog.caseResults(cases,filter));
  }
  const rows = items.slice(0,limit).map(item => {
    if (!papers) return caseRow(item);
    const n = linkedCases(item).length;
    return `<div class="record"><div><small>${e(item.id)} · ${n} linked ${n === 1 ? "case" : "cases"}</small>
      <h3><a href="${route("paper",item.key)}">${e(item.title)}</a></h3></div>${icon("arrow")}</div>`;
  }).join("");
  const noun = papers ? "paper" : "distinct case";
  const count = `${fmt(items.length)} ${noun}${items.length === 1 ? "" : "s"}` +
    (total > items.length ? ` · ${fmt(total)} matching records` : "");
  records.innerHTML = `<p>${count}</p>${rows ||
    '<div class="empty">No results. Try fewer terms or reset the filters.</div>'}
    ${limit < items.length ? '<button class="more" data-more>Show more</button>' : ""}`;
}
let debounce;
$("#filters").oninput = () => {
  clearTimeout(debounce);
  debounce = setTimeout(() => { limit = 24; renderRecords(); },150);
};
$("#filters").onsubmit = ev => { ev.preventDefault(); renderRecords(); };
$("#filters").onreset = () => setTimeout(() => { limit = 24; renderRecords(); });

function renderSaved() {
  const saved = new Set(workspace.saved);
  const briefs = board.filter(b => saved.has(route("problem",b.id)));
  const selected = [...saved].filter(key => key.startsWith("#case="));
  const records = selected.map(key => byId.get(decodeURIComponent(key.slice(6)))).filter(Boolean);
  const missing = records.length < selected.length && !full;
  if (missing) loadArchive();
  $("#collection").innerHTML = [
    workspace.drafts.length ? `<h2>My problems</h2>${workspace.drafts.map(d => detailLink("draft",d.id,d.title)).join("")}` : "",
    briefs.length ? `<h2>Saved briefs</h2><div class="grid">${briefs.map(b => card(b,true)).join("")}</div>` : "",
    selected.length ? `<h2>Saved cases</h2>${Catalog.byTitle(records).map(caseRow).join("")}${missing ? progress() : ""}` : "",
  ].join("") || '<div class="empty">No saved work yet. Bookmark a <a href="#board">problem</a> or <button class="text" data-add>add your own</button>.</div>';
}
function briefDetail(b) {
  const t = b.transfer;
  const ref = Catalog.source(t.source);
  const sources = Catalog.sources(b.sources).filter(src => src.key !== ref?.key);
  const key = route("problem",b.id);
  const related = Catalog.byTitle(b.caseIds.map(id => byId.get(id)).filter(Boolean));
  return `${detailHead(b.field,b.title,key)}
    <p>${e(b.problem)}</p>${section("Who this affects",b.affected)}
    <div class="panel transfer"><div class="kicker">${icon("link")} Borrow from ${e(t.field)}</div>
      <h2>${e(t.example)}</h2><p>${e(t.mechanism)}</p>
      ${external(ref)}
      ${section("What to borrow",t.borrow)}
      ${section("Where the analogy breaks",t.limit)}</div>
    ${section("Already tried",b.tried)}${section("What the evidence shows",b.evidence)}
    ${section("Limits of the evidence",b.limits)}
    <div class="references">${sources.map(src => external(src)).join("")}</div>
    <div class="panel test"><div class="kicker">${icon("flask")} Proposed experiment</div>
      ${section("Hypothesis",b.approach)}${section("Next test",b.experiment)}
      ${noteForm(key)}</div>
    ${related.length ? `<h3>Related archive cases</h3>${related.map(caseLink).join("")}` : ""}`;
}
function detailHead(label,title,key) {
  return `<div class="bar"><div class="kicker">${e(label)}</div><div class="actions">
    ${bookmark(key)}<button class="icon" aria-label="Copy link" title="Copy link" data-copy>${icon("link")}</button>
    </div></div><h2 id="detail-title">${e(title)}</h2>`;
}
function noteForm(key) {
  return `<form data-notes="${e(key)}"><label>My test notes<textarea rows="4" maxlength="10000" placeholder="Metric, baseline, result, decision…">${e(workspace.notes[key])}</textarea></label>
    <div class="actions"><button class="primary">Save in workspace</button><button type="button" data-export>Export text</button></div>
    <small>Private to this browser. Save before closing.</small></form>`;
}
function caseDetail(c) {
  const key = route("case",c.id);
  const papers = [...(research.byCase.get(c.id) || [])];
  const notes = [...(research.notes.get(c.id)?.values() || [])];
  const src = Catalog.source({ url:c.source_url });
  const inline = [c.unlock,c.then,c.now,c.blocker].some(text => text?.includes(`](${c.source_url})`));
  const variants = cases.filter(other => other.titleKey === c.titleKey && other.id !== c.id);
  const otherSources = Catalog.sources(variants.map(v => ({url:v.source_url})))
    .filter(other => other.key !== src?.key);
  const capabilities = data.caps[c.blockerType] || [];
  const otherIds = new Set(capabilities.flatMap(([, , ids]) => ids));
  otherIds.delete(c.id);
  const otherCases = Catalog.byTitle([...otherIds].map(id => byId.get(id)).filter(other => other && other.titleKey !== c.titleKey));
  return `${detailHead([c.from,c.era].filter(Boolean).join(" · "),c.title,key)}
    <small>${e(statusNames[c.status] || c.status)} · ${c.score == null ? "" : `${e(c.score)}/100 · `}Estimated status and score, not measured outcomes</small>
    ${section("Background",c.then || c.blurb)}
    ${section(c.blockerType || "Bottleneck",c.blocker)}
    ${section(`Potential contribution${c.unlocks.length ? " from "+c.unlocks.join(", ") : ""}`,c.unlock)}
    ${section("Reported outcome",c.now)}
    ${src ? inline ? "" : external(src,"Read case source") : "<small>No separate case source recorded. Treat this account as a research lead.</small>"}
    ${variants.length ? `<details><summary>Other records grouped under this title</summary>
      ${variants.map(caseLink).join("")}
      ${otherSources.map(other => external(other,`Additional source: ${other.id}`)).join("<br>")}</details>` : ""}
    ${c.diff?.length || c.impact?.length ? `<details><summary>Reported comparisons and impact</summary>
      ${(c.diff || []).map(([name,then,now]) => `<p><b>${e(name)}</b>: ${e(then)} → ${e(now)}</p>`).join("")}
      ${(c.impact || []).map(([n,label]) => `<p><b>${e(n)}</b> · ${e(label)}</p>`).join("")}</details>` : ""}
    ${capabilities.length ? `<details><summary>Other approaches to this bottleneck</summary>
      ${capabilities.map(([field,what]) => `<p>${e(field)} · ${e(what)}</p>`).join("")}
      ${otherCases.map(caseLink).join("")}</details>` : ""}
    ${papers.length ? `<h3>Machine-linked papers</h3><p>Possible connections only. A paper does not verify this case.</p>
      ${papers.map(p => detailLink("paper",p.key,p.title)).join("")}` : ""}
    ${notes.length ? `<details><summary>Unsourced seed notes · not evidence</summary>${notes.map(n => `<p>${e(n.headline)}</p>`).join("")}</details>` : ""}
    ${noteForm(key)}`;
}
function paperMatch(rows) {
  const [row, ...others] = [...rows].sort((a,b) => (b.scores?.judge ?? 0) - (a.scores?.judge ?? 0));
  const meta = [row.date,row.match_source,...(row.taxonomy?.intersection_labels || []),
    row.scores?.judge != null ? `Model relevance ${row.scores.judge}` : "Not scored",
    row.scores?.extraction_confidence != null ? `Extraction confidence ${row.scores.extraction_confidence}` : ""];
  return `<p>${e(row.mechanism || row.rationale || row.headline)}</p>
    <small>${e(meta.filter(Boolean).join(" · "))}</small>
    ${others.length ? `<details><summary>Other extractions of this same paper</summary>
      ${others.map(r => `<p>${e(r.headline)}</p>`).join("")}</details>` : ""}`;
}
function paperDetail(p) {
  return `<div class="kicker">${e(p.id)}</div><h2 id="detail-title">${e(p.title)}</h2>
    ${external(p,"Read original paper")}<p>Machine-generated associations, not findings of the paper. Scores estimate relevance, not success.</p>
    ${linkedCases(p).map(c => `<div class="lead">${caseLink(c)}
      ${paperMatch(p.cases.get(c.id))}</div>`).join("")}`;
}
function draftForm(d) {
  return `<h2 id="detail-title">${d ? "Edit" : "Add"} a problem</h2><p>Keep your own research question and look for connections. This stays in your browser.</p>
    <form id="draft" data-id="${e(d?.id)}">
      <label>Short title<input required name="title" maxlength="140" value="${e(d?.title || query.slice(0,140))}"></label>
      <label>Problem field<select name="field">${options("Not sure",data.fields)}</select></label>
      <label>What is blocking you?<textarea name="problem" required maxlength="600" rows="4">${e(d?.problem ?? query)}</textarea></label>
      <label>What have you tried? (optional)<textarea name="tried" maxlength="2500" rows="3">${e(d?.tried)}</textarea></label>
      <button class="primary">Save and find connections ${icon("arrow")}</button>
    </form>`;
}
function draftDetail(d) {
  return `<div class="kicker">Private problem${d.field ? " · " + e(d.field) : ""}</div><h2 id="detail-title">${e(d.title)}</h2>
    <p>${e(d.problem)}</p>${section("Already tried",d.tried)}
    <div class="actions"><button class="primary" data-find="${e(d.id)}">Find connections</button>
      <button data-edit="${e(d.id)}">Edit</button><button data-delete="${e(d.id)}">Delete</button></div>
    ${noteForm(route("draft",d.id))}`;
}

function renderDetail() {
  const params = new URLSearchParams(location.hash.slice(1));
  const [kind,id] = [...params][0] || [];
  let content;
  const item = collection => collection.find(row => row.id === id);
  if (kind === "problem" && item(board)) content = briefDetail(item(board));
  if (kind === "paper") {
    const paper = research.papers.find(p => p.key === id);
    if (paper) content = paperDetail(paper);
  }
  if (kind === "case") {
    if (byId.has(id)) content = caseDetail(byId.get(id));
    else if (!full) {
      loadArchive();
      content = `<h2 id="detail-title">Case file</h2>${progress()}`;
    }
  }
  if (kind === "draft" && item(workspace.drafts)) content = draftDetail(item(workspace.drafts));
  if (kind === "new" || kind === "edit") content = draftForm(item(workspace.drafts));
  $("article").innerHTML = content || '<h2 id="detail-title">Record not found</h2><p>It may be private to a different browser or missing from this archive.</p>';
  if ($("#draft")) $("#draft").elements.field.value = item(workspace.drafts)?.field || "";
  if (!dialog.open) {
    lastFocus = document.activeElement;
    dialog.showModal();
  }
  dialog.scrollTop = 0;
  $("#close").focus({ preventScroll:true });
}

function navigate(hash,replace = false) {
  const detail = hash.includes("=");
  const state = detail ? { parent:view, depth:(history.state?.depth || 0) + 1 } : {};
  history[replace ? "replaceState" : "pushState"](state,"",hash);
  renderRoute();
}
function renderRoute() {
  const hash = location.hash.slice(1);
  const detail = hash.includes("=");
  const target = detail ? history.state?.parent : hash;
  const next = ["cases","feed","saved"].includes(target) ? target : "board";
  const changed = next !== view;
  view = next;
  const section = view === "feed" ? "cases" : view;
  $$("main > section").forEach(s => s.hidden = s.id !== section);
  $$("nav a").forEach(a => a.hash === "#" + section ? a.setAttribute("aria-current","page") : a.removeAttribute("aria-current"));
  if (changed) {
    if (view === "board") renderBoard();
    else if (view === "saved") renderSaved();
    else {
      limit = 24;
      filters.q.value = "";
      renderRecords();
    }
    window.scrollTo(0,0);
  }
  if (detail) renderDetail();
  else if (dialog.open) {
    dialog.close();
    // Browsers may focus the fragment target after popstate, even if it is
    // not a control. Restore the opener after fragment navigation completes.
    const opener = lastFocus?.isConnected && !changed ? lastFocus : $("#main");
    requestAnimationFrame(() => {
      if (!dialog.open) opener.focus({ preventScroll:true });
    });
  }
}
const closeDetail = single => {
  const depth = history.state?.depth || 0;
  if (depth) history.go(single ? -1 : -depth);
  else navigate("#"+view,true);
};
$("#back").onclick = () => closeDetail(true);
$("#close").onclick = () => closeDetail(false);
dialog.oncancel = ev => { ev.preventDefault(); closeDetail(false); };
window.onpopstate = renderRoute;
function toggleSave(button) {
  const key = button.dataset.save;
  const saved = new Set(workspace.saved);
  if (saved.has(key)) saved.delete(key);
  else saved.add(key);
  workspace.saved = [...saved];
  persist();
  $$("[data-save]").filter(b => b.dataset.save === key).forEach(b => {
    b.setAttribute("aria-pressed", saved.has(key));
    b.setAttribute("aria-label", saved.has(key) ? "Remove from workspace" : "Save to workspace");
    b.title = saved.has(key) ? "Unsave" : "Save";
  });
  notify(saved.has(key) ? "Saved in workspace" : "Removed from workspace");
  if (view === "saved") renderSaved();
}
function exportNotes() {
  const links = $$("article a.out").map(a => a.href);
  const notes = $("article textarea").value;
  const form = $("article form");
  form.hidden = true;
  const text = [$("article").innerText, ...new Set(links), "\nMy notes", notes].join("\n");
  form.hidden = false;
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text], { type:"text/plain" }));
  a.download = "threadline-notes.txt";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href),1000);
}
document.addEventListener("click", async ev => {
  const action = ev.target.closest("button,a");
  if (!action || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
  if (action.matches(".skip")) {
    ev.preventDefault();
    const section = $("main section:not([hidden])");
    section.tabIndex = -1;
    section.focus();
    section.scrollIntoView({ block:"start" });
    return;
  }
  if (action.matches('a[href^="#"]')) {
    ev.preventDefault();
    if (action.hash === "#board") find("");
    navigate(action.hash);
    return;
  }
  const d = action.dataset;
  if ("save" in d) toggleSave(action);
  if ("example" in d) find(d.example);
  if ("retry" in d) { failed = false; loadArchive(); refreshArchive(); }
  if ("more" in d) {
    const old = limit;
    limit += 24;
    renderRecords();
    $$(".record h3 a")[old]?.focus();
  }
  if ("copy" in d) {
    try { await navigator.clipboard.writeText(location.href); notify("Link copied"); }
    catch { window.prompt("Copy this link",location.href); }
  }
  if ("add" in d) navigate("#new=problem");
  if ("export" in d) exportNotes();
  if ("edit" in d) navigate(route("edit",d.edit));
  if ("find" in d) {
    const draft = workspace.drafts.find(row => row.id === d.find);
    navigate("#board");
    find(draft.problem,draft.field);
  }
  if ("delete" in d && confirm("Delete this private problem and its notes?")) {
    workspace.drafts = workspace.drafts.filter(row => row.id !== d.delete);
    delete workspace.notes[route("draft",d.delete)];
    persist();
    navigate("#saved",true);
    renderSaved();
  }
});

dialog.addEventListener("submit", ev => {
  ev.preventDefault();
  const form = ev.target;
  if (form.id === "draft") {
    const draft = Object.fromEntries(new FormData(form));
    draft.title = draft.title.trim();
    draft.problem = draft.problem.trim();
    if (!Catalog.identity(draft.title) || !draft.problem) return notify("Please add a title and a problem.");
    draft.id = form.dataset.id || crypto.randomUUID();
    if (workspace.drafts.some(d => d.id !== draft.id && Catalog.identity(d.title) === Catalog.identity(draft.title))) {
      return notify("A private problem with this title already exists.");
    }
    workspace.drafts = [draft,...workspace.drafts.filter(d => d.id !== draft.id)];
    persist();
    navigate("#board",true);
    find(draft.problem,draft.field);
    notify("Problem saved in workspace");
  } else {
    const key = form.dataset.notes;
    workspace.notes[key] = form.querySelector("textarea").value;
    if (!key.startsWith("#draft") && !workspace.saved.includes(key)) toggleSave($("article [data-save]"));
    persist();
    notify("Notes saved in workspace");
  }
});
renderRoute();
if (window.THREADLINE_API_BASE) syncAPI();
