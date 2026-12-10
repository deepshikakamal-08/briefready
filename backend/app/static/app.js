// BriefReady frontend: plain JavaScript, no build step.
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const EXAMPLES = [
  ["Bakery website", "Hi, I need a website for my bakery. Something modern, nothing too fancy. I want customers to be able to order. Need it soon."],
  ["Fitness logo", "Looking for a logo for my new fitness brand. Make it bold and memorable. I'll know it when I see it."],
  ["Tailor app", "We want an app like Swiggy but for local tailors. Students should love it. Can you tell me how long it will take?"],
  ["Clinic site (clear)", "We need a 5 page website for our dental clinic: Home, About, Services, Gallery and Contact. Patients should be able to book appointments online. We will provide all photos and text. Deadline is 20 January and our budget is Rs 25,000."],
  ["Tanglish", "Bro en shop ku oru simple ah website venum, seekiram mudichidunga. Budget konjam kammi dhan. Products list and WhatsApp order button irundha podhum."],
];

let data = null;

// ---------- paste view ----------
const req = $("#req");
req.addEventListener("input", () => ($("#count").textContent = `${req.value.length} / 5000`));
EXAMPLES.forEach(([label, text]) => {
  const b = document.createElement("button");
  b.type = "button"; b.className = "chip"; b.textContent = label;
  b.onclick = () => { req.value = text; req.dispatchEvent(new Event("input")); req.focus(); };
  $("#exampleBtns").appendChild(b);
});
fetch("/api/types").then((r) => r.json()).then((types) => {
  types.forEach((t) => { const o = document.createElement("option"); o.value = t.id; o.textContent = t.label; $("#ptype").appendChild(o); });
}).catch(() => {});

$("#form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = req.value.trim();
  const err = $("#err");
  err.hidden = true;
  if (text.length < 10) { err.textContent = "Please paste a client request (at least a few words)."; err.hidden = false; return; }
  show("loading");
  const slow = setTimeout(() => ($("#loadMsg").textContent = "Still working… the first request can take up to a minute while the server wakes up."), 6000);
  try {
    const r = await fetch("/api/review", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text, project_type: $("#ptype").value || null }) });
    const body = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(body.detail || "Something went wrong. Please try again.");
    data = body;
    renderAll();
    show("reviewView");
  } catch (ex) {
    show("pasteView");
    err.textContent = ex.message || "Could not reach the server. Please try again."; err.hidden = false;
  } finally {
    clearTimeout(slow); $("#loadMsg").textContent = "Reading the request…";
  }
});
$("#back").onclick = () => { show("pasteView"); req.focus(); };

function show(id) {
  ["pasteView", "loading", "reviewView"].forEach((v) => ($("#" + v).hidden = v !== id));
  window.scrollTo(0, 0);
}

// ---------- review ----------
function renderAll() {
  const s = data.stats;
  $("#summary").innerHTML =
    `<span class="pill t">${esc(data.project_type_label)}</span>` +
    `<span class="pill c">✔ ${s.confirmed} confirmed</span>` +
    `<span class="pill u">? ${s.unclear} unclear</span>` +
    `<span class="pill m">✖ ${s.missing} missing</span>`;
  const n = $("#notice");
  n.hidden = !data.notice; n.textContent = data.notice ? "⚠️ " + data.notice : "";
  const red = Object.entries(data.redactions || {});
  $("#redactNote").hidden = !red.length;
  $("#redactNote").textContent = red.length ? "Masked before analysis: " + red.map(([k, v]) => `${v} ${k.toLowerCase()}${v > 1 ? "s" : ""}`).join(", ") : "";
  renderOriginal();
  renderReview();
  renderBrief();
  renderQuestions();
  selectTab("review");
}

function renderOriginal() {
  const text = data.text;
  const spans = data.items.slice().sort((a, b) => a.start - b.start);
  let html = "", pos = 0;
  for (const it of spans) {
    if (it.start < pos) continue; // skip overlaps
    html += esc(text.slice(pos, it.start));
    const cls = it.status === "confirmed" ? "c" : "u";
    const label = it.status === "confirmed" ? "Confirmed" : "Unclear";
    html += `<mark class="${cls}" data-id="${it.id}" title="${label}: ${esc(it.field_label)}" tabindex="0">${esc(text.slice(it.start, it.end))}<span class="sr-only"> (${label})</span></mark>`;
    pos = it.end;
  }
  html += esc(text.slice(pos));
  $("#orig").innerHTML = html;
  $("#orig").querySelectorAll("mark").forEach((m) => {
    const go = () => focusItem(m.dataset.id, true);
    m.onclick = go; m.onkeydown = (e) => e.key === "Enter" && go();
  });
}

function focusItem(id, fromText) {
  document.querySelectorAll("mark.focus").forEach((m) => m.classList.remove("focus"));
  const m = document.querySelector(`mark[data-id="${id}"]`);
  if (m) { m.classList.add("focus"); if (!fromText) m.scrollIntoView({ block: "center", behavior: "smooth" }); }
  if (fromText) { selectTab("review"); const b = document.querySelector(`.item[data-id="${id}"]`); b && b.scrollIntoView({ block: "center", behavior: "smooth" }); b && b.focus(); }
}

function renderReview() {
  const conf = data.items.filter((i) => i.status === "confirmed");
  const unc = data.items.filter((i) => i.status === "unclear");
  const item = (i) => `<button type="button" class="item" data-id="${i.id}"><b>${esc(i.field_label)}:</b> ${esc(i.value)} · <q>${esc(i.quote)}</q>${i.note ? `<span class="note">${esc(i.note)}</span>` : ""}</button>`;
  let h = "";
  h += `<div class="group c"><h3>✔ CONFIRMED (${conf.length})</h3>${conf.map(item).join("") || '<p class="muted">Nothing was stated clearly enough to confirm.</p>'}</div>`;
  h += `<div class="group u"><h3>? UNCLEAR (${unc.length})</h3>${unc.map(item).join("") || '<p class="muted">No vague wording found.</p>'}</div>`;
  h += `<div class="group m"><h3>✖ MISSING (${data.missing.length})</h3>${data.missing.map((m) => `<div class="item"><b>${esc(m.label)}</b>: not mentioned</div>`).join("") || '<p class="muted">Every key decision is covered.</p>'}</div>`;
  if (data.rejected.length) {
    h += `<details class="rej"><summary>🛡️ ${data.rejected.length} AI suggestion${data.rejected.length > 1 ? "s" : ""} removed by the verifier</summary>
      <p class="muted small">The AI proposed these, but their quoted words are not in the request, so they were not trusted.</p>
      <ul>${data.rejected.map((r) => `<li>${esc(r.value)} <span class="muted">(quote: "${esc(r.quote)}"; ${esc(r.reason)})</span></li>`).join("")}</ul></details>`;
  }
  $("#pane-review").innerHTML = h;
  $("#pane-review").querySelectorAll("button.item").forEach((b) => (b.onclick = () => focusItem(b.dataset.id, false)));
}

function renderBrief() {
  const b = data.brief;
  let h = `<label class="field"><span><b>Title</b></span><textarea id="bTitle" rows="1">${esc(b.title)}</textarea></label>`;
  for (const s of b.sections) {
    const src = s.source.length ? `Source: ${s.source.map((q) => `"${esc(q)}"`).join(", ")}` : s.client_said.length ? `Client said: ${s.client_said.map((q) => `"${esc(q)}"`).join(", ")} (vague)` : "Not mentioned by the client";
    h += `<div class="field"><label for="f-${s.field}">${esc(s.label)} <span class="badge ${s.status}">${s.status}</span></label>
      <textarea id="f-${s.field}" data-label="${esc(s.label)}" rows="1">${esc(s.value)}</textarea><div class="src">${src}</div></div>`;
  }
  h += `<h3>Deliverables checklist</h3>`;
  h += b.checklist.length ? `<ul class="checklist" id="checklist">${b.checklist.map((c) => `<li contenteditable="true">☐ ${esc(c.text)}</li>`).join("")}</ul>` : `<p class="muted">${esc(b.checklist_note)}</p>`;
  h += `<div class="actions"><button type="button" class="primary" id="copyBrief">Copy brief</button></div>`;
  $("#pane-brief").innerHTML = h;
  $("#copyBrief").onclick = () => {
    const lines = [$("#bTitle").value, ""];
    $("#pane-brief").querySelectorAll("textarea[data-label]").forEach((t) => lines.push(`${t.dataset.label}: ${t.value}`));
    const cl = [...document.querySelectorAll("#checklist li")].map((li) => li.textContent.trim());
    if (cl.length) lines.push("", "Deliverables checklist:", ...cl);
    lines.push("", "Fields marked 'To be confirmed' still need the client's answer.");
    copy(lines.join("\n"), "Brief copied");
  };
}

function renderQuestions() {
  const qs = data.questions;
  let h = `<p class="muted small">Ranked by how likely the gap is to cause a dispute. Edit, untick or reorder before sending.</p>`;
  h += qs.map((q) => `<div class="q"><input type="checkbox" aria-label="Include question" ${q.included ? "checked" : ""} data-q="${q.id}">
    <span class="pr ${q.priority}">${q.priority}</span><textarea data-q="${q.id}" rows="2">${esc(q.text)}</textarea></div>`).join("");
  h += `<div class="actions"><button type="button" class="primary" id="copyQ">Copy questions (WhatsApp)</button><button type="button" class="ghost" id="copyQe">Copy as email</button></div>`;
  $("#pane-questions").innerHTML = h;
  const chosen = () => qs.filter((q) => document.querySelector(`input[data-q="${q.id}"]`).checked).map((q) => document.querySelector(`textarea[data-q="${q.id}"]`).value.trim()).filter(Boolean);
  $("#copyQ").onclick = () => copy(["Hi! Before we start, could you confirm a few things? 🙂", ...chosen().map((t, i) => `${i + 1}. ${t}`), "Thanks!"].join("\n"), "Questions copied");
  $("#copyQe").onclick = () => copy(["Hello,", "", "Thank you for the project details. Before we begin, could you please confirm the following:", "", ...chosen().map((t, i) => `${i + 1}. ${t}`), "", "Best regards"].join("\n"), "Email copied");
}

// ---------- tabs, copy, dialogs ----------
function selectTab(name) {
  ["review", "brief", "questions"].forEach((t) => {
    $("#tab-" + t).setAttribute("aria-selected", String(t === name));
    $("#pane-" + t).hidden = t !== name;
  });
}
["review", "brief", "questions"].forEach((t) => ($("#tab-" + t).onclick = () => selectTab(t)));

async function copy(text, msg) {
  try { await navigator.clipboard.writeText(text); }
  catch { const ta = document.createElement("textarea"); ta.value = text; document.body.appendChild(ta); ta.select(); document.execCommand("copy"); ta.remove(); }
  const t = $("#toast"); t.textContent = "✔ " + msg; t.hidden = false; setTimeout(() => (t.hidden = true), 1800);
}
$("#howBtn").onclick = () => $("#howDlg").showModal();
$("#privBtn").onclick = () => $("#privDlg").showModal();
document.querySelectorAll("[data-close]").forEach((b) => (b.onclick = () => b.closest("dialog").close()));
