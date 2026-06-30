import { preferredArtifactOrder, statusLabel, statusTone } from "./format.mjs";

const state = {
  taskId: "",
  artifacts: [],
};

const els = {
  refreshWorkspace: document.querySelector("#refresh-workspace"),
  workspaceSummary: document.querySelector("#workspace-summary"),
  repoGrid: document.querySelector("#repo-grid"),
  skillList: document.querySelector("#skill-list"),
  taskForm: document.querySelector("#task-form"),
  taskType: document.querySelector("#task-type"),
  taskInput: document.querySelector("#task-input"),
  collectTask: document.querySelector("#collect-task"),
  analyzeTask: document.querySelector("#analyze-task"),
  taskStatus: document.querySelector("#task-status"),
  taskMeta: document.querySelector("#task-meta"),
  artifactTabs: document.querySelector("#artifact-tabs"),
  artifactContent: document.querySelector("#artifact-content"),
  toast: document.querySelector("#toast"),
};

async function apiJson(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const text = await response.text();
  const payload = text ? JSON.parse(text) : {};
  if (!response.ok) {
    throw new Error(payload.error || `HTTP ${response.status}`);
  }
  return payload;
}

async function apiText(path) {
  const response = await fetch(path);
  const text = await response.text();
  if (!response.ok) {
    throw new Error(text || `HTTP ${response.status}`);
  }
  return text;
}

async function loadWorkspace() {
  const workspace = await apiJson("/api/workspace/status");
  const dirtyCount = workspace.repos.filter((repo) => repo.dirty).length;
  els.workspaceSummary.textContent = `${workspace.repos.length} 个 repo，${dirtyCount} 个有未提交变更`;
  els.repoGrid.innerHTML = workspace.repos.map(renderRepo).join("");
  els.skillList.innerHTML = workspace.skills.map(renderSkill).join("");
}

function renderRepo(repo) {
  const dirty = repo.dirty ? "dirty" : "clean";
  return `
    <article class="repo-card ${dirty}">
      <div class="repo-title">
        <strong>${escapeHtml(repo.name)}</strong>
        <span>${repo.dirty ? "有变更" : "干净"}</span>
      </div>
      <dl>
        <dt>branch</dt><dd>${escapeHtml(repo.branch || "-")}</dd>
        <dt>commit</dt><dd>${escapeHtml(repo.commit || "-")}</dd>
        <dt>remote</dt><dd>${escapeHtml(repo.remote_url || "-")}</dd>
        <dt>root</dt><dd>${escapeHtml(repo.git_root || repo.path || "-")}</dd>
      </dl>
    </article>
  `;
}

function renderSkill(skill) {
  return `
    <div class="skill-row">
      <strong>${escapeHtml(skill.name)}</strong>
      <span>${skill.exists ? "可读" : "缺失"}</span>
    </div>
  `;
}

async function createTask(event) {
  event.preventDefault();
  const rawInput = els.taskInput.value.trim();
  if (!rawInput) {
    showToast("请先填写任务输入");
    return;
  }
  const payload = { raw_input: rawInput };
  if (els.taskType.value) payload.task_type = els.taskType.value;
  const task = await apiJson("/api/tasks", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  state.taskId = task.task_id;
  els.collectTask.disabled = false;
  els.analyzeTask.disabled = true;
  await loadTask(task.task_id);
  showToast(`已创建任务 ${task.task_id}`);
}

async function collectTask() {
  if (!state.taskId) return;
  await apiJson(`/api/tasks/${encodeURIComponent(state.taskId)}/collect`, { method: "POST", body: "{}" });
  els.analyzeTask.disabled = false;
  await loadTask(state.taskId);
  showToast("证据已收集");
}

async function analyzeTask() {
  if (!state.taskId) return;
  await apiJson(`/api/tasks/${encodeURIComponent(state.taskId)}/analyze`, { method: "POST", body: "{}" });
  await loadTask(state.taskId);
  showToast("草稿已生成");
}

async function loadTask(taskId) {
  const detail = await apiJson(`/api/tasks/${encodeURIComponent(taskId)}`);
  const task = detail.task;
  state.artifacts = preferredArtifactOrder(detail.artifacts);
  els.taskStatus.className = `status ${statusTone(task.status)}`;
  els.taskStatus.textContent = statusLabel(task.status);
  els.taskMeta.innerHTML = `
    <dl>
      <dt>task</dt><dd>${escapeHtml(task.task_id)}</dd>
      <dt>type</dt><dd>${escapeHtml(task.task_type)}</dd>
      <dt>path</dt><dd>${escapeHtml(detail.task_dir)}</dd>
    </dl>
  `;
  els.artifactTabs.innerHTML = state.artifacts.map((artifact) => (
    `<button type="button" data-artifact="${escapeHtml(artifact)}">${escapeHtml(artifact)}</button>`
  )).join("");
  if (state.artifacts.length > 0) {
    await loadArtifact(state.artifacts[0]);
  }
}

async function loadArtifact(filename) {
  const text = await apiText(`/api/tasks/${encodeURIComponent(state.taskId)}/artifacts/${encodeURIComponent(filename)}`);
  els.artifactContent.textContent = text;
  for (const button of els.artifactTabs.querySelectorAll("button")) {
    button.classList.toggle("active", button.dataset.artifact === filename);
  }
}

function showToast(message) {
  els.toast.textContent = message;
  els.toast.classList.add("visible");
  window.setTimeout(() => els.toast.classList.remove("visible"), 2200);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

els.refreshWorkspace.addEventListener("click", () => loadWorkspace().catch((error) => showToast(error.message)));
els.taskForm.addEventListener("submit", (event) => createTask(event).catch((error) => showToast(error.message)));
els.collectTask.addEventListener("click", () => collectTask().catch((error) => showToast(error.message)));
els.analyzeTask.addEventListener("click", () => analyzeTask().catch((error) => showToast(error.message)));
els.artifactTabs.addEventListener("click", (event) => {
  const target = event.target;
  if (target instanceof HTMLButtonElement && target.dataset.artifact) {
    loadArtifact(target.dataset.artifact).catch((error) => showToast(error.message));
  }
});

loadWorkspace().catch((error) => showToast(error.message));
