const state = { rzpFile: null, bankFile: null, lastResult: null };

function wireDropzone(zoneId, inputId, nameId, key) {
  const zone = document.getElementById(zoneId);
  const input = document.getElementById(inputId);
  const nameEl = document.getElementById(nameId);

  const setFile = (file) => {
    if (!file) return;
    state[key] = file;
    nameEl.textContent = file.name;
    zone.classList.add("filled");
    updateRunState();
  };

  zone.addEventListener("click", () => input.click());
  input.addEventListener("change", () => setFile(input.files[0]));

  ["dragover", "dragleave", "drop"].forEach((evt) => {
    zone.addEventListener(evt, (e) => {
      e.preventDefault();
      zone.classList.toggle("drag-over", evt === "dragover");
    });
  });
  zone.addEventListener("drop", (e) => setFile(e.dataTransfer.files[0]));
}

function updateRunState() {
  document.getElementById("run-btn").disabled = !(state.rzpFile && state.bankFile);
}

function showError(msg) {
  const el = document.getElementById("error-msg");
  el.textContent = msg;
  el.hidden = !msg;
}

function setBusy(busy, label) {
  const btn = document.getElementById("run-btn");
  const sample = document.getElementById("sample-btn");
  btn.disabled = busy || !(state.rzpFile && state.bankFile);
  sample.disabled = busy;
  btn.textContent = busy ? label : "Run reconciliation";
}

function renderResults(data) {
  state.lastResult = data;
  document.getElementById("results").hidden = false;

  document.getElementById("stat-total").textContent = data.summary.total;
  document.getElementById("stat-matched").textContent = data.summary.matched;
  document.getElementById("stat-resolved").textContent = data.summary.resolved;
  document.getElementById("stat-missing").textContent = data.summary.missing;

  const note = document.getElementById("ai-note");
  if (data.ai_error) {
    note.hidden = false;
    note.textContent = data.ai_error;
  } else {
    note.hidden = true;
  }

  fillTable("table-matched", "count-matched", data.matched, (r) => [
    r.rzp_id, r.bank_ref_id, r.amount, r.date,
  ], 4);

  fillTable("table-resolved", "count-resolved", data.resolved, (r) => [
    r.rzp_id, r.bank_ref_id, tagHtml(r.category, false), r.reasoning,
  ], 4, true);

  fillTable("table-missing", "count-missing", data.missing, (r) => [
    r.rzp_id, tagHtml(r.category, true), r.reasoning,
  ], 3, true);
}

function tagHtml(text, isMissing) {
  return `<span class="tag${isMissing ? " missing" : ""}">${escapeHtml(text || "")}</span>`;
}

function escapeHtml(str) {
  const d = document.createElement("div");
  d.textContent = str;
  return d.innerHTML;
}

function fillTable(tableId, countId, rows, mapRow, colCount, allowHtml) {
  const tbody = document.querySelector(`#${tableId} tbody`);
  tbody.innerHTML = "";
  document.getElementById(countId).textContent = rows.length;

  if (!rows.length) {
    const tr = document.createElement("tr");
    tr.className = "empty-row";
    const td = document.createElement("td");
    td.colSpan = colCount;
    td.textContent = "none";
    tr.appendChild(td);
    tbody.appendChild(tr);
    return;
  }

  for (const r of rows) {
    const tr = document.createElement("tr");
    for (const cell of mapRow(r)) {
      const td = document.createElement("td");
      if (allowHtml) td.innerHTML = cell;
      else td.textContent = cell;
      tr.appendChild(td);
    }
    tbody.appendChild(tr);
  }
}

async function submitReconcile(formData, endpoint) {
  showError("");
  setBusy(true, "Reconciling…");
  try {
    const res = await fetch(endpoint, { method: "POST", body: formData });
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(body.detail || `Request failed (${res.status})`);
    }
    renderResults(await res.json());
  } catch (err) {
    showError(err.message || "Something went wrong.");
  } finally {
    setBusy(false);
  }
}

document.getElementById("run-btn").addEventListener("click", () => {
  const fd = new FormData();
  fd.append("rzp_file", state.rzpFile);
  fd.append("bank_file", state.bankFile);
  submitReconcile(fd, "/api/reconcile");
});

document.getElementById("sample-btn").addEventListener("click", () => {
  submitReconcile(new FormData(), "/api/sample");
});

document.getElementById("export-btn").addEventListener("click", () => {
  const data = state.lastResult;
  if (!data) return;

  const lines = [["rzp_id", "bank_ref_id", "status", "category", "reasoning"].join(",")];
  for (const r of data.matched) lines.push([r.rzp_id, r.bank_ref_id, "matched", "", ""].map(csvCell).join(","));
  for (const r of data.resolved) lines.push([r.rzp_id, r.bank_ref_id, "ai_resolved", r.category, r.reasoning].map(csvCell).join(","));
  for (const r of data.missing) lines.push([r.rzp_id, r.bank_ref_id || "N/A", "missing", r.category, r.reasoning].map(csvCell).join(","));

  const blob = new Blob([lines.join("\n")], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "reconciliation.csv";
  a.click();
  URL.revokeObjectURL(url);
});

function csvCell(v) {
  const s = String(v ?? "");
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

wireDropzone("rzp-zone", "rzp-input", "rzp-name", "rzpFile");
wireDropzone("bank-zone", "bank-input", "bank-name", "bankFile");
