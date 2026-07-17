// Research Agent - minimal frontend controller.
// Talks to the FastAPI backend under /api/v1 using plain fetch calls.

const state = { sessionId: null, documentId: null };

function $(selector) { return document.querySelector(selector); }

function switchTab(tabId) {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === tabId);
  });
  document.querySelectorAll(".panel").forEach((panel) => {
    panel.classList.toggle("active", panel.id === `panel-${tabId}`);
  });
}

function renderBadges(container, items) {
  container.innerHTML = items.map((item) => `<span class="badge">${item}</span>`).join("");
}

async function callApi(path, body) {
  const response = await fetch(`/api/v1/${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || "Request failed");
  }
  return data;
}

function setLoading(resultEl, label) {
  resultEl.innerHTML = `<span class="spinner"></span>${label}`;
}

function setError(resultEl, message) {
  resultEl.innerHTML = `<p class="error">Error: ${message}</p>`;
}

async function handleResearch() {
  const topic = $("#research-topic").value.trim();
  const resultEl = $("#research-result");
  if (!topic) return;
  setLoading(resultEl, "Researching topic...");
  try {
    const data = await callApi("research", { topic, session_id: state.sessionId });
    state.sessionId = data.session_id;
    resultEl.innerHTML = `<h3>Answer</h3><div>${data.answer}</div>`;
    const badges = document.createElement("div");
    renderBadges(badges, data.skills_used);
    resultEl.appendChild(badges);
  } catch (err) {
    setError(resultEl, err.message);
  }
}

async function handleCompare() {
  const item_a = $("#compare-a").value.trim();
  const item_b = $("#compare-b").value.trim();
  const criteria = $("#compare-criteria").value.trim();
  const resultEl = $("#compare-result");
  if (!item_a || !item_b) return;
  setLoading(resultEl, "Comparing...");
  try {
    const data = await callApi("compare", {
      item_a,
      item_b,
      criteria: criteria ? criteria.split(",").map((c) => c.trim()) : [],
      session_id: state.sessionId,
    });
    state.sessionId = data.session_id;
    resultEl.innerHTML = `<h3>Comparison</h3><div>${data.comparison}</div>`;
  } catch (err) {
    setError(resultEl, err.message);
  }
}

async function handleReport() {
  const topic = $("#report-topic").value.trim();
  const resultEl = $("#report-result");
  if (!topic) return;
  setLoading(resultEl, "Generating report...");
  try {
    const data = await callApi("reports", { topic, session_id: state.sessionId });
    state.sessionId = data.session_id;
    const r = data.report;
    resultEl.innerHTML = `
      <h3>${r.title}</h3>
      <p><strong>Executive Summary</strong><br>${r.executive_summary}</p>
      <p><strong>Detailed Analysis</strong><br>${r.detailed_analysis}</p>
      <p><strong>Recommendations</strong><br>${r.recommendations.map((x) => "- " + x).join("<br>")}</p>
      <p><strong>Sources</strong><br>${r.sources.map((s) => `- ${s.title}${s.url ? " (" + s.url + ")" : ""}`).join("<br>")}</p>
    `;
  } catch (err) {
    setError(resultEl, err.message);
  }
}

async function handleSummarize() {
  const text = $("#summarize-text").value.trim();
  const resultEl = $("#summarize-result");
  if (!text) return;
  setLoading(resultEl, "Summarizing...");
  try {
    const data = await callApi("summarize", { text, session_id: state.sessionId, max_sentences: 5 });
    state.sessionId = data.session_id;
    resultEl.innerHTML = `<h3>Summary</h3><div>${data.summary}</div>`;
  } catch (err) {
    setError(resultEl, err.message);
  }
}

async function handleExtract() {
  const text = $("#extract-text").value.trim();
  const resultEl = $("#extract-result");
  if (!text) return;
  setLoading(resultEl, "Extracting findings...");
  try {
    const data = await callApi("extract-findings", { text, session_id: state.sessionId, max_findings: 7 });
    state.sessionId = data.session_id;
    resultEl.innerHTML =
      "<h3>Key Findings</h3>" +
      data.findings.map((f) => `<div>- ${f.statement} <span class="badge">confidence ${f.confidence}</span></div>`).join("");
  } catch (err) {
    setError(resultEl, err.message);
  }
}

async function handlePlan() {
  const objective = $("#plan-objective").value.trim();
  const resultEl = $("#plan-result");
  if (!objective) return;
  setLoading(resultEl, "Creating action plan...");
  try {
    const data = await callApi("action-plan", { objective, session_id: state.sessionId });
    state.sessionId = data.session_id;
    resultEl.innerHTML =
      "<h3>Action Plan</h3>" +
      data.action_items
        .map((a) => `<div><strong>${a.step_number}. ${a.title}</strong> <span class="badge">${a.priority}</span><br>${a.description}</div>`)
        .join("<br>");
  } catch (err) {
    setError(resultEl, err.message);
  }
}

async function handleReferences() {
  const topic = $("#references-topic").value.trim();
  const resultEl = $("#references-result");
  if (!topic) return;
  setLoading(resultEl, "Gathering references...");
  try {
    const data = await callApi("references", { topic, session_id: state.sessionId });
    state.sessionId = data.session_id;
    resultEl.innerHTML =
      "<h3>References</h3>" +
      data.sources.map((s) => `<div>- ${s.title}${s.url ? ` (<a href="${s.url}" target="_blank" rel="noopener">${s.url}</a>)` : ""}</div>`).join("");
  } catch (err) {
    setError(resultEl, err.message);
  }
}

async function handleUpload() {
  const fileInput = $("#pdf-file");
  const resultEl = $("#pdf-result");
  if (!fileInput.files.length) return;
  setLoading(resultEl, "Uploading & extracting PDF...");
  const formData = new FormData();
  formData.append("file", fileInput.files[0]);
  try {
    const response = await fetch("/api/v1/documents", { method: "POST", body: formData });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Upload failed");
    state.documentId = data.document_id;
    resultEl.innerHTML = `<h3>Uploaded</h3><div>document_id: <code>${data.document_id}</code><br>${data.characters_extracted} characters extracted. You can now reference this document_id in Summarize or Extract Findings tabs.</div>`;
  } catch (err) {
    setError(resultEl, err.message);
  }
}

function wireUp() {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });
  $("#research-btn").addEventListener("click", handleResearch);
  $("#compare-btn").addEventListener("click", handleCompare);
  $("#report-btn").addEventListener("click", handleReport);
  $("#summarize-btn").addEventListener("click", handleSummarize);
  $("#extract-btn").addEventListener("click", handleExtract);
  $("#plan-btn").addEventListener("click", handlePlan);
  $("#references-btn").addEventListener("click", handleReferences);
  $("#pdf-btn").addEventListener("click", handleUpload);
  switchTab("research");
}

document.addEventListener("DOMContentLoaded", wireUp);
