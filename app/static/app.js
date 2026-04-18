const form = document.getElementById("scan-form");
const fileInput = document.getElementById("apk-file");
const submitBtn = document.getElementById("submit-btn");
const statusEl = document.getElementById("status");

const runtimeBtn = document.getElementById("runtime-btn");
const runtimeLogInput = document.getElementById("runtime-log");
const runtimeStatusEl = document.getElementById("runtime-status");

const adbBtn = document.getElementById("adb-btn");
const adbPackageInput = document.getElementById("adb-package");
const adbLinesInput = document.getElementById("adb-lines");
const adbPathInput = document.getElementById("adb-path");
const adbStatusEl = document.getElementById("adb-status");

const routerModeEl = document.getElementById("router-mode");
const routerDryRunEl = document.getElementById("router-dry-run");
const routerConfigEl = document.getElementById("router-config");
const routerApplyBtn = document.getElementById("router-apply-btn");
const routerApplyStatusEl = document.getElementById("router-apply-status");

const exportMdBtn = document.getElementById("export-md-btn");
const exportPdfBtn = document.getElementById("export-pdf-btn");
const exportDocxBtn = document.getElementById("export-docx-btn");
const exportFilesEl = document.getElementById("export-files");
const markdownPreviewEl = document.getElementById("markdown-preview");

const resultEl = document.getElementById("result");
const runtimeResultEl = document.getElementById("runtime-result");
const policyResultEl = document.getElementById("policy-result");

let currentStaticReport = null;
let currentRuntimeReport = null;
let currentPolicy = null;
const SIMULATION_ONLY = true;

function setText(id, value) {
  const el = document.getElementById(id);
  if (el) el.textContent = value;
}

function setBar(id, value, total) {
  const pct = total > 0 ? Math.round((value / total) * 100) : 0;
  const el = document.getElementById(id);
  if (el) el.style.width = `${pct}%`;
}

function safeParseJson(text) {
  if (!text || !text.trim()) {
    return null;
  }
  try {
    return JSON.parse(text);
  } catch {
    throw new Error("Invalid config JSON");
  }
}

function renderFindings(tbodyId, findings) {
  const tbody = document.getElementById(tbodyId);
  tbody.innerHTML = "";
  for (const f of findings || []) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${f.id || "-"}</td>
      <td>${f.severity || "-"}</td>
      <td>${f.title || "-"}<br><small>${f.description || ""}</small></td>
      <td>${f.evidence || "-"}</td>
      <td>${f.recommendation || "-"}</td>
    `;
    tbody.appendChild(tr);
  }
}

function renderStatic(report) {
  const s = report.summary;
  setText("risk-level", String(report.risk_level || "-").toUpperCase());
  setText("risk-score", report.score ?? "-");
  setText("total-findings", s.total ?? 0);

  setText("count-high", s.high ?? 0);
  setText("count-medium", s.medium ?? 0);
  setText("count-low", s.low ?? 0);

  setBar("bar-high", s.high ?? 0, s.total ?? 0);
  setBar("bar-medium", s.medium ?? 0, s.total ?? 0);
  setBar("bar-low", s.low ?? 0, s.total ?? 0);

  renderFindings("findings-body", report.findings);
  resultEl.classList.remove("hidden");
}

function renderRuntime(report) {
  const s = report.summary;
  setText("runtime-risk-level", String(report.risk_level || "-").toUpperCase());
  setText("runtime-risk-score", report.score ?? "-");
  setText("runtime-total-findings", s.total ?? 0);

  renderFindings("runtime-findings-body", report.findings);
  runtimeResultEl.classList.remove("hidden");
}

function renderPolicy(policy) {
  setText("policy-level", String(policy.action_level || "-").toUpperCase());
  setText("policy-notes", policy.notes || "");

  const list = document.getElementById("router-actions");
  list.innerHTML = "";
  for (const action of policy.actions || []) {
    const li = document.createElement("li");
    li.textContent = action;
    list.appendChild(li);
  }

  policyResultEl.classList.remove("hidden");
}

async function callJson(url, body) {
  const resp = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await resp.json();
  if (!resp.ok) {
    throw new Error(data.detail || "Request failed");
  }
  return data;
}

async function refreshPolicy() {
  if (!currentStaticReport) {
    return;
  }
  const data = await callJson("/api/router/policy", {
    static_report: currentStaticReport,
    runtime_report: currentRuntimeReport,
  });
  currentPolicy = data;
  renderPolicy(data);
}

async function scanStaticApk(file) {
  const fd = new FormData();
  fd.append("file", file);

  const resp = await fetch("/api/scan", { method: "POST", body: fd });
  const data = await resp.json();
  if (!resp.ok) {
    throw new Error(data.detail || "Scan failed");
  }
  return data;
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const file = fileInput.files?.[0];
  if (!file) {
    statusEl.textContent = "Please select an APK file first.";
    return;
  }

  submitBtn.disabled = true;
  statusEl.textContent = "Running static scan...";
  try {
    const report = await scanStaticApk(file);
    currentStaticReport = report;
    renderStatic(report);
    await refreshPolicy();
    statusEl.textContent = `Static scan completed: ${report.file_name}`;
  } catch (err) {
    statusEl.textContent = `Error: ${err.message}`;
  } finally {
    submitBtn.disabled = false;
  }
});

runtimeBtn.addEventListener("click", async () => {
  const logText = runtimeLogInput.value.trim();
  if (!logText) {
    runtimeStatusEl.textContent = "Please paste runtime logs first.";
    return;
  }

  runtimeBtn.disabled = true;
  runtimeStatusEl.textContent = "Analyzing runtime logs...";
  try {
    const data = await callJson("/api/runtime/analyze", { log_text: logText });
    currentRuntimeReport = data;
    renderRuntime(data);
    await refreshPolicy();
    runtimeStatusEl.textContent = "Runtime analysis completed.";
  } catch (err) {
    runtimeStatusEl.textContent = `Error: ${err.message}`;
  } finally {
    runtimeBtn.disabled = false;
  }
});

adbBtn.addEventListener("click", async () => {
  adbBtn.disabled = true;
  adbStatusEl.textContent = "Collecting logs via ADB and analyzing...";
  try {
    const data = await callJson("/api/runtime/collect-analyze", {
      package_name: adbPackageInput.value.trim() || null,
      lines: Number(adbLinesInput.value || 200),
      adb_path: adbPathInput.value.trim() || "adb",
    });
    currentRuntimeReport = data.runtime_report;
    renderRuntime(currentRuntimeReport);
    await refreshPolicy();
    adbStatusEl.textContent = `Collection completed, ${data.adb.line_count} lines processed.`;
  } catch (err) {
    adbStatusEl.textContent = `Error: ${err.message}`;
  } finally {
    adbBtn.disabled = false;
  }
});

routerApplyBtn.addEventListener("click", async () => {
  if (!currentPolicy) {
    routerApplyStatusEl.textContent = "Generate policy first via static or runtime analysis.";
    return;
  }

  routerApplyBtn.disabled = true;
  routerApplyStatusEl.textContent = "Applying policy...";
  try {
    const config = safeParseJson(routerConfigEl.value);
    const data = await callJson("/api/router/apply", {
      policy: currentPolicy,
      mode: SIMULATION_ONLY ? "mock" : routerModeEl.value,
      dry_run: SIMULATION_ONLY ? true : routerDryRunEl.value === "true",
      config: SIMULATION_ONLY ? null : config,
    });
    const detail = data.detail ? ` / ${data.detail}` : "";
    routerApplyStatusEl.textContent = `Apply result: ${data.mode} / applied=${data.applied} / dry_run=${data.dry_run}${detail}`;
  } catch (err) {
    routerApplyStatusEl.textContent = `Error: ${err.message}`;
  } finally {
    routerApplyBtn.disabled = false;
  }
});

exportMdBtn.addEventListener("click", async () => {
  if (!currentStaticReport) {
    markdownPreviewEl.textContent = "Run static scan first.";
    return;
  }

  try {
    const data = await callJson("/api/report/markdown", {
      static_report: currentStaticReport,
      runtime_report: currentRuntimeReport,
      router_policy: currentPolicy,
    });
    markdownPreviewEl.textContent = data.markdown;
  } catch (err) {
    markdownPreviewEl.textContent = `Error: ${err.message}`;
  }
});

async function exportFile(format) {
  if (!currentStaticReport) {
    throw new Error("Run static scan first.");
  }
  return callJson("/api/report/export", {
    format,
    static_report: currentStaticReport,
    runtime_report: currentRuntimeReport,
    router_policy: currentPolicy,
  });
}

function addExportLink(item) {
  const li = document.createElement("li");
  const a = document.createElement("a");
  a.href = item.download_url;
  a.textContent = `${item.file_name} (${item.size} bytes)`;
  a.target = "_blank";
  li.appendChild(a);
  exportFilesEl.prepend(li);
}

exportPdfBtn.addEventListener("click", async () => {
  try {
    const data = await exportFile("pdf");
    addExportLink(data);
  } catch (err) {
    markdownPreviewEl.textContent = `Error: ${err.message}`;
  }
});

exportDocxBtn.addEventListener("click", async () => {
  try {
    const data = await exportFile("docx");
    addExportLink(data);
  } catch (err) {
    markdownPreviewEl.textContent = `Error: ${err.message}`;
  }
});
