"use strict";
let alerts = [];
let filter = "all";

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
}

function sparkline(points) {
  if (!points || points.length < 2) return "";
  const w = 120, h = 24, min = Math.min(...points), max = Math.max(...points), span = (max - min) || 1;
  const d = points.map((p, i) => `${(i / (points.length - 1)) * w},${h - ((p - min) / span) * h}`).join(" ");
  return `<svg width="${w}" height="${h}" aria-hidden="true"><polyline fill="none" stroke="#1F3A5F" stroke-width="1.5" points="${d}"/></svg>`;
}

function render() {
  const shown = alerts.filter(a => filter === "all" || a.status === filter);
  const byStatus = s => alerts.filter(a => a.status === s).length;
  document.getElementById("counts").textContent =
    `${shown.length} shown. Open ${byStatus("open")}, acknowledged ${byStatus("acknowledged")}, closed ${byStatus("closed")}.`;
  document.getElementById("list").innerHTML = shown.map(a => `
    <article class="alert" style="--c:${esc(a.level_color)}" data-call="${esc(a.call_id)}">
      <div class="row">
        <span class="badge">L${esc(a.level)} ${esc(a.level_word)}</span>
        <span class="headline">${esc(a.headline)}</span>
        <span class="status">${esc(a.status)}</span>
        <span class="meta">${esc(a.patient_ref)} · ${esc(a.rule_pack.pack_id)} · ${esc(a.created_at)}</span>
      </div>
      ${a.emergency_note ? `<div class="note">${esc(a.emergency_note)}</div>` : ""}
      ${a.placeholder ? `<div class="placeholder">${esc(a.soap.A)}</div>` : ""}
      ${a.wearable ? `<div class="wearable">${sparkline(a.wearable.points)}<span>${esc(a.wearable.label)}. ${esc(a.wearable.note)}</span></div>` : ""}
      <details>
        <summary>SOAP and provenance</summary>
        <dl>
          <dt>S</dt><dd>${esc(a.soap.S)}</dd>
          <dt>O</dt><dd>${esc(a.soap.O)}</dd>
          <dt>A</dt><dd>${esc(a.soap.A)}</dd>
          <dt>P</dt><dd>${esc(a.soap.P)}</dd>
        </dl>
        <div>Rules fired: ${a.fired_rules.length ? a.fired_rules.map(esc).join(", ") : "none"}</div>
        <div class="banner">Rule pack ${esc(a.rule_pack.pack_id)} (${esc(a.rule_pack.version)}): ${esc(a.rule_pack.status)}</div>
      </details>
    </article>`).join("");
}

document.getElementById("filters").addEventListener("click", e => {
  const b = e.target.closest("button");
  if (!b) return;
  filter = b.dataset.status;
  document.querySelectorAll("#filters button").forEach(x => x.classList.toggle("active", x === b));
  render();
});

fetch("/api/alerts").then(r => r.json()).then(data => { alerts = data; render(); });
