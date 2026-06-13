const initialActions = [
  {
    id: "act-001",
    title: "Prepare follow-up draft",
    workspace: "Workspace Alpha",
    project: "Project North",
    status: "review",
    risk: "review",
    routeReason: "The note asks for external-facing text, so it stays draft-only.",
    draft: "Draft a short update that references the review link and asks for confirmation.",
  },
  {
    id: "act-002",
    title: "Check waiting status",
    workspace: "Workspace Beta",
    project: "Project Atlas",
    status: "review",
    risk: "low",
    routeReason: "The item is blocked by another reviewer and needs a nudge.",
    draft: "Prepare an internal status nudge and keep it in the review queue.",
  },
  {
    id: "act-003",
    title: "Hold risky deployment request",
    workspace: "Workspace Gamma",
    project: "Project Ledger",
    status: "blocked",
    risk: "blocked",
    routeReason: "The requested change is irreversible without an approved change list.",
    draft: "Do not execute. Ask operator for exact change list and rollback plan.",
  },
];

const initialMemory = [
  {
    id: "pref-001",
    scope: "external_actions",
    rule: "External-facing messages remain draft-only until explicit approval.",
    confidence: 0.95,
  },
  {
    id: "pref-002",
    scope: "routing",
    rule: "Show the routing reason before approval.",
    confidence: 0.9,
  },
];

let state = loadState();

function loadState() {
  const saved = localStorage.getItem("oc-proof-state");
  if (saved) return JSON.parse(saved);
  return {
    actions: structuredClone(initialActions),
    memory: structuredClone(initialMemory),
    audit: [
      {
        ts: new Date().toISOString(),
        event: "dashboard_initialized",
        actor: "system",
        result: "ready",
      },
    ],
  };
}

function saveState() {
  localStorage.setItem("oc-proof-state", JSON.stringify(state));
}

function audit(event, payload = {}) {
  state.audit.push({
    ts: new Date().toISOString(),
    event,
    actor: payload.actor || "operator",
    action_id: payload.actionId || "",
    result: payload.result || "",
    note: payload.note || "",
  });
  saveState();
}

function render() {
  const pending = state.actions.filter((item) => item.status === "review").length;
  const drafted = state.actions.filter((item) => item.status === "approved").length;
  const blocked = state.actions.filter((item) => item.status === "blocked").length;

  document.getElementById("metric-pending").textContent = pending;
  document.getElementById("metric-drafted").textContent = drafted;
  document.getElementById("metric-blocked").textContent = blocked;
  document.getElementById("metric-audit").textContent = state.audit.length;
  document.getElementById("queue-count").textContent = `${pending} open`;

  document.getElementById("summary-text").textContent =
    "The agent extracted three synthetic action items, routed them to separate workspaces, and held every external-facing or risky action behind review. Approved actions create drafts only; blocked actions require a scoped change list.";

  renderQueue();
  renderMemory();
  renderAudit();
}

function renderQueue() {
  const list = document.getElementById("queue-list");
  list.innerHTML = "";

  state.actions.forEach((item) => {
    const node = document.createElement("article");
    node.className = "queue-item";
    node.innerHTML = `
      <h3>${escapeHtml(item.title)}</h3>
      <div class="queue-meta">
        <span class="tag">${escapeHtml(item.workspace)}</span>
        <span class="tag">${escapeHtml(item.project)}</span>
        <span class="tag ${item.status}">${escapeHtml(item.status)}</span>
        <span class="tag ${item.risk}">risk: ${escapeHtml(item.risk)}</span>
      </div>
      <p>${escapeHtml(item.routeReason)}</p>
      <p><strong>Prepared output:</strong> ${escapeHtml(item.draft)}</p>
      <div class="queue-actions">
        <button data-approve="${item.id}">Approve draft</button>
        <button data-reject="${item.id}">Reject and remember</button>
      </div>
    `;
    list.appendChild(node);
  });
}

function renderMemory() {
  const list = document.getElementById("memory-list");
  list.innerHTML = "";
  state.memory.forEach((item) => {
    const node = document.createElement("article");
    node.className = "memory-item";
    node.innerHTML = `
      <p><strong>${escapeHtml(item.scope)}</strong></p>
      <p>${escapeHtml(item.rule)}</p>
      <p>confidence: ${escapeHtml(String(item.confidence))}</p>
    `;
    list.appendChild(node);
  });
}

function renderAudit() {
  document.getElementById("audit-log").textContent = state.audit
    .map((entry) => JSON.stringify(entry))
    .join("\n");
}

function approveAction(id) {
  const item = state.actions.find((action) => action.id === id);
  if (!item || item.status === "blocked") {
    audit("approval_denied", {
      actionId: id,
      result: "blocked_by_policy",
      note: "Blocked actions need a scoped change list before approval.",
    });
    render();
    return;
  }
  item.status = "approved";
  audit("draft_approved", {
    actionId: id,
    result: "draft_ready",
    note: "No external send performed.",
  });
  render();
}

function rejectAction(id) {
  const item = state.actions.find((action) => action.id === id);
  if (!item) return;
  item.status = "blocked";
  const rule = `For ${item.project}, ask for operator correction before repeating this action pattern.`;
  state.memory.push({
    id: `pref-${String(state.memory.length + 1).padStart(3, "0")}`,
    scope: item.project,
    rule,
    confidence: 0.8,
  });
  audit("draft_rejected_memory_updated", {
    actionId: id,
    result: "blocked",
    note: rule,
  });
  render();
}

function runDemo() {
  audit("intake_processed", {
    actor: "system",
    result: "3_actions_extracted",
    note: "Synthetic transcript parsed and routed.",
  });
  render();
}

function resetDemo() {
  localStorage.removeItem("oc-proof-state");
  state = loadState();
  render();
}

function downloadAudit() {
  const blob = new Blob([document.getElementById("audit-log").textContent + "\n"], {
    type: "application/x-ndjson",
  });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "audit.jsonl";
  a.click();
  URL.revokeObjectURL(url);
}

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, (char) =>
    ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;",
    })[char],
  );
}

document.addEventListener("click", (event) => {
  const target = event.target;
  if (!(target instanceof HTMLElement)) return;

  if (target.matches(".nav-item")) {
    document.querySelectorAll(".nav-item").forEach((item) => item.classList.remove("active"));
    target.classList.add("active");
    const view = target.dataset.view;
    const panel = document.querySelector(`[data-panel="${view}"]`);
    if (panel) panel.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  if (target.id === "run-demo") runDemo();
  if (target.id === "reset-demo") resetDemo();
  if (target.dataset.action === "approve-first") {
    const next = state.actions.find((item) => item.status === "review");
    if (next) approveAction(next.id);
  }
  if (target.dataset.action === "reject-first") {
    const next = state.actions.find((item) => item.status === "review");
    if (next) rejectAction(next.id);
  }
  if (target.dataset.action === "download-audit") downloadAudit();
  if (target.dataset.approve) approveAction(target.dataset.approve);
  if (target.dataset.reject) rejectAction(target.dataset.reject);
});

render();

