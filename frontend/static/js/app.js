const state = {
  user: null,
  projects: [],
  currentProjectId: null,
  board: null,
  lastAnimatedTaskId: null,
};

const els = {
  authView: document.getElementById("auth-view"),
  appView: document.getElementById("app-view"),
  navUserArea: document.getElementById("nav-user-area"),
  currentUserBadge: document.getElementById("current-user-badge"),
  projectSelector: document.getElementById("project-selector"),
  btnManageMembers: document.getElementById("btn-manage-members"),
  emptyProjectsState: document.getElementById("empty-projects-state"),
  boardContainer: document.getElementById("board-container"),
  projectBanner: document.getElementById("project-banner"),
  projectTitle: document.getElementById("project-title"),
  projectDescription: document.getElementById("project-description"),
  projectStateBadge: document.getElementById("project-state-badge"),
  projectProgressText: document.getElementById("project-progress-text"),
  projectProgressBar: document.getElementById("project-progress-bar"),
  filterSearch: document.getElementById("filter-search"),
  filterAssignee: document.getElementById("filter-assignee"),
  colTodo: document.getElementById("col-todo"),
  colDoing: document.getElementById("col-doing"),
  colDone: document.getElementById("col-done"),
  countTodo: document.getElementById("count-todo"),
  countDoing: document.getElementById("count-doing"),
  countDone: document.getElementById("count-done"),
  toastContainer: document.getElementById("toast-container"),
};

const projectModal = new bootstrap.Modal(document.getElementById("projectModal"));
const taskModal = new bootstrap.Modal(document.getElementById("taskModal"));
const membersModal = new bootstrap.Modal(document.getElementById("membersModal"));

async function api(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    credentials: "same-origin",
    ...options,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.error || "Erro ao comunicar com o servidor.");
  }
  return data;
}

function showToast(message, variant = "primary") {
  const toastEl = document.createElement("div");
  toastEl.className = `toast align-items-center text-bg-${variant} border-0`;
  toastEl.setAttribute("role", "alert");
  toastEl.innerHTML = `
    <div class="d-flex">
      <div class="toast-body">${escapeHtml(message)}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
    </div>
  `;
  els.toastContainer.appendChild(toastEl);
  const toast = new bootstrap.Toast(toastEl, { delay: 3000 });
  toast.show();
  toastEl.addEventListener("hidden.bs.toast", () => toastEl.remove());
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}

async function init() {
  bindEvents();
  setupDragAndDrop();
  try {
    const data = await api("/api/auth/me");
    onAuthenticated(data.user);
  } catch {
    showAuthView();
  }
}

function showAuthView() {
  state.user = null;
  els.authView.classList.remove("d-none");
  els.appView.classList.add("d-none");
  els.navUserArea.classList.add("d-none");
  els.navUserArea.classList.remove("d-flex");
}

async function onAuthenticated(user) {
  state.user = user;
  els.currentUserBadge.textContent = user.name;
  els.authView.classList.add("d-none");
  els.appView.classList.remove("d-none");
  els.navUserArea.classList.remove("d-none");
  els.navUserArea.classList.add("d-flex");
  await loadProjects();
}

async function loadProjects() {
  const data = await api("/api/projects");
  state.projects = data.projects;
  renderProjectSelector();

  if (state.projects.length === 0) {
    els.emptyProjectsState.classList.remove("d-none");
    els.boardContainer.classList.add("d-none");
    els.btnManageMembers.classList.add("d-none");
    return;
  }

  els.emptyProjectsState.classList.add("d-none");
  els.boardContainer.classList.remove("d-none");

  const validCurrent = state.projects.some((p) => p.id === state.currentProjectId);
  if (!validCurrent) {
    state.currentProjectId = state.projects[0].id;
  }
  els.projectSelector.value = String(state.currentProjectId);
  await loadBoard(state.currentProjectId);
}

function renderProjectSelector() {
  els.projectSelector.innerHTML = "";
  state.projects.forEach((project) => {
    const option = document.createElement("option");
    option.value = String(project.id);
    option.textContent = `${project.name} (${project.progress.percent_done}%)`;
    els.projectSelector.appendChild(option);
  });
}

async function loadBoard(projectId) {
  const board = await api(`/api/projects/${projectId}/board`);
  state.board = board;
  renderBoard();
}

function renderBoard() {
  const { project, current_role, members, tasks, progress } = state.board;
  els.projectTitle.textContent = project.name;
  els.projectDescription.textContent = project.description || "Sem descrição.";

  if (current_role === "admin") {
    els.btnManageMembers.classList.remove("d-none");
  } else {
    els.btnManageMembers.classList.add("d-none");
  }

  renderProgress(progress);
  populateMemberSelects(members);
  renderTasks(tasks);
}

function renderProgress(progress) {
  const stateMap = {
    empty: { label: "Sem tarefas", badge: "text-bg-secondary", bar: "bg-secondary" },
    pending: { label: "Pendente", badge: "text-bg-primary", bar: "bg-primary" },
    in_progress: { label: "Em Progresso", badge: "text-bg-warning", bar: "bg-warning text-dark" },
    completed: { label: "Concluído", badge: "text-bg-success", bar: "bg-success" },
  };
  const cfg = stateMap[progress.state] || stateMap.empty;

  els.projectBanner.className = `card border-0 shadow-sm rounded-4 mb-4 transition-all project-state-${progress.state}`;
  els.projectStateBadge.className = `badge rounded-pill ${cfg.badge}`;
  els.projectStateBadge.textContent = cfg.label;
  els.projectProgressText.textContent = `${progress.percent_done}% (${progress.done}/${progress.total} concluídas)`;
  els.projectProgressBar.style.width = `${progress.percent_done}%`;
  els.projectProgressBar.className = `progress-bar progress-bar-striped progress-bar-animated ${cfg.bar}`;
}

function populateMemberSelects(members) {
  const currentFilter = els.filterAssignee.value;
  els.filterAssignee.innerHTML = '<option value="">Todos os responsáveis</option>';
  const taskAssignee = document.getElementById("task-assignee-input");
  taskAssignee.innerHTML = '<option value="">Sem responsável</option>';

  members.forEach((m) => {
    const optFilter = document.createElement("option");
    optFilter.value = String(m.user_id);
    optFilter.textContent = m.name;
    els.filterAssignee.appendChild(optFilter);

    const optTask = document.createElement("option");
    optTask.value = String(m.user_id);
    optTask.textContent = m.name;
    taskAssignee.appendChild(optTask);
  });
  els.filterAssignee.value = currentFilter;
}

function renderTasks(tasks) {
  const search = els.filterSearch.value.trim().toLowerCase();
  const assigneeFilter = els.filterAssignee.value;

  const filtered = tasks.filter((t) => {
    const matchesSearch =
      !search ||
      t.title.toLowerCase().includes(search) ||
      (t.description || "").toLowerCase().includes(search);
    const matchesAssignee = !assigneeFilter || String(t.assignee_id || "") === assigneeFilter;
    return matchesSearch && matchesAssignee;
  });

  const groups = { todo: [], doing: [], done: [] };
  filtered.forEach((t) => {
    if (groups[t.status]) groups[t.status].push(t);
  });

  els.countTodo.textContent = groups.todo.length;
  els.countDoing.textContent = groups.doing.length;
  els.countDone.textContent = groups.done.length;

  renderColumn(els.colTodo, groups.todo);
  renderColumn(els.colDoing, groups.doing);
  renderColumn(els.colDone, groups.done);
  state.lastAnimatedTaskId = null;
}

function renderColumn(container, tasks) {
  container.innerHTML = "";
  if (tasks.length === 0) {
    container.innerHTML = `<div class="text-center text-muted small py-4">Nenhuma tarefa aqui</div>`;
    return;
  }

  const badgeMap = {
    todo: { label: "To Do", cls: "text-bg-primary" },
    doing: { label: "Doing", cls: "text-bg-warning" },
    done: { label: "Done", cls: "text-bg-success" },
  };

  tasks.forEach((task) => {
    const card = document.createElement("div");
    const flash = state.lastAnimatedTaskId === task.id ? "task-transition-flash" : "";
    card.className = `card task-card status-${task.status} border-0 shadow-sm rounded-3 mb-3 ${flash}`;
    card.draggable = true;
    card.dataset.taskId = String(task.id);

    const badge = badgeMap[task.status];
    const assigneeBadge = task.assignee_name
      ? `<span class="badge text-bg-light border text-dark"><i class="bi bi-person me-1"></i>${escapeHtml(task.assignee_name)}</span>`
      : `<span class="badge text-bg-light border text-muted">Sem responsável</span>`;

    card.innerHTML = `
      <div class="card-body p-3">
        <div class="d-flex justify-content-between align-items-start gap-2 mb-2">
          <h6 class="task-title fw-bold mb-0">${escapeHtml(task.title)}</h6>
          <span class="badge ${badge.cls}">${badge.label}</span>
        </div>
        ${task.description ? `<p class="small text-muted mb-2">${escapeHtml(task.description)}</p>` : ""}
        <div class="d-flex justify-content-between align-items-center flex-wrap gap-2 mt-2">
          ${assigneeBadge}
          <div class="btn-group btn-group-sm">
            ${task.status !== "todo" ? `<button class="btn btn-outline-secondary" data-move="todo" title="Mover para To Do"><i class="bi bi-arrow-left"></i></button>` : ""}
            ${task.status !== "doing" ? `<button class="btn btn-outline-warning" data-move="doing" title="Mover para Doing"><i class="bi bi-play-fill"></i></button>` : ""}
            ${task.status !== "done" ? `<button class="btn btn-outline-success" data-move="done" title="Mover para Done"><i class="bi bi-check-lg"></i></button>` : ""}
            <button class="btn btn-outline-primary" data-edit="${task.id}" title="Editar"><i class="bi bi-pencil"></i></button>
            <button class="btn btn-outline-danger" data-delete="${task.id}" title="Excluir"><i class="bi bi-trash"></i></button>
          </div>
        </div>
      </div>
    `;

    card.addEventListener("dragstart", (e) => {
      card.classList.add("dragging");
      e.dataTransfer.setData("text/plain", String(task.id));
    });
    card.addEventListener("dragend", () => card.classList.remove("dragging"));

    card.querySelectorAll("[data-move]").forEach((btn) => {
      btn.addEventListener("click", () => moveTaskStatus(task.id, btn.dataset.move));
    });
    card.querySelector("[data-edit]").addEventListener("click", () => openEditTaskModal(task));
    card.querySelector("[data-delete]").addEventListener("click", () => deleteTask(task.id));

    container.appendChild(card);
  });
}

function setupDragAndDrop() {
  document.querySelectorAll(".kanban-dropzone").forEach((zone) => {
    zone.addEventListener("dragover", (e) => {
      e.preventDefault();
      zone.classList.add("drag-over");
    });
    zone.addEventListener("dragleave", () => zone.classList.remove("drag-over"));
    zone.addEventListener("drop", async (e) => {
      e.preventDefault();
      zone.classList.remove("drag-over");
      const taskId = Number(e.dataTransfer.getData("text/plain"));
      const targetStatus = zone.dataset.status;
      if (taskId && targetStatus) {
        await moveTaskStatus(taskId, targetStatus);
      }
    });
  });
}

async function moveTaskStatus(taskId, newStatus) {
  const existing = state.board.tasks.find((t) => t.id === taskId);
  if (!existing || existing.status === newStatus) return;

  try {
    const data = await api(`/api/tasks/${taskId}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status: newStatus }),
    });
    state.lastAnimatedTaskId = taskId;
    state.board.tasks = state.board.tasks.map((t) => (t.id === taskId ? data.task : t));
    state.board.progress = data.progress;
    renderProgress(data.progress);
    renderTasks(state.board.tasks);
    syncProjectSelectorProgress(data.progress);
  } catch (err) {
    showToast(err.message, "danger");
  }
}

function syncProjectSelectorProgress(progress) {
  const proj = state.projects.find((p) => p.id === state.currentProjectId);
  if (proj) {
    proj.progress = progress;
    renderProjectSelector();
    els.projectSelector.value = String(state.currentProjectId);
  }
}

function openCreateTaskModal() {
  document.getElementById("task-modal-title").textContent = "Nova Tarefa";
  document.getElementById("task-id-input").value = "";
  document.getElementById("task-title-input").value = "";
  document.getElementById("task-desc-input").value = "";
  document.getElementById("task-status-input").value = "todo";
  document.getElementById("task-assignee-input").value = "";
  document.getElementById("task-status-group").classList.remove("d-none");
  taskModal.show();
}

function openEditTaskModal(task) {
  document.getElementById("task-modal-title").textContent = "Editar Tarefa";
  document.getElementById("task-id-input").value = String(task.id);
  document.getElementById("task-title-input").value = task.title;
  document.getElementById("task-desc-input").value = task.description || "";
  document.getElementById("task-assignee-input").value = task.assignee_id ? String(task.assignee_id) : "";
  document.getElementById("task-status-group").classList.add("d-none");
  taskModal.show();
}

async function deleteTask(taskId) {
  try {
    const data = await api(`/api/tasks/${taskId}`, { method: "DELETE" });
    state.board.tasks = state.board.tasks.filter((t) => t.id !== taskId);
    state.board.progress = data.progress;
    renderProgress(data.progress);
    renderTasks(state.board.tasks);
    syncProjectSelectorProgress(data.progress);
    showToast("Tarefa excluída.", "secondary");
  } catch (err) {
    showToast(err.message, "danger");
  }
}

function renderMembersModal() {
  const list = document.getElementById("members-list");
  list.innerHTML = "";
  state.board.members.forEach((m) => {
    const li = document.createElement("li");
    li.className = "list-group-item d-flex justify-content-between align-items-center px-0";
    li.innerHTML = `
      <div>
        <div class="fw-semibold">${escapeHtml(m.name)}</div>
        <div class="small text-muted">${escapeHtml(m.email)} · <span class="badge text-bg-light border">${m.role}</span></div>
      </div>
      <button class="btn btn-sm btn-outline-danger" data-remove-member="${m.user_id}">Remover</button>
    `;
    li.querySelector("[data-remove-member]").addEventListener("click", async () => {
      try {
        await api(`/api/projects/${state.currentProjectId}/members/${m.user_id}`, { method: "DELETE" });
        await loadBoard(state.currentProjectId);
        renderMembersModal();
        showToast("Membro removido.", "secondary");
      } catch (err) {
        showToast(err.message, "danger");
      }
    });
    list.appendChild(li);
  });
}

function bindEvents() {
  document.getElementById("login-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const data = await api("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({
          email: document.getElementById("login-email").value,
          password: document.getElementById("login-password").value,
        }),
      });
      await onAuthenticated(data.user);
    } catch (err) {
      showToast(err.message, "danger");
    }
  });

  document.getElementById("register-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const data = await api("/api/auth/register", {
        method: "POST",
        body: JSON.stringify({
          name: document.getElementById("register-name").value,
          email: document.getElementById("register-email").value,
          password: document.getElementById("register-password").value,
        }),
      });
      await onAuthenticated(data.user);
    } catch (err) {
      showToast(err.message, "danger");
    }
  });

  document.getElementById("btn-logout").addEventListener("click", async () => {
    await api("/api/auth/logout", { method: "POST" });
    showAuthView();
  });

  els.projectSelector.addEventListener("change", async (e) => {
    state.currentProjectId = Number(e.target.value);
    await loadBoard(state.currentProjectId);
  });

  document.getElementById("btn-new-project").addEventListener("click", () => projectModal.show());
  document.getElementById("btn-empty-new-project").addEventListener("click", () => projectModal.show());

  document.getElementById("project-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const data = await api("/api/projects", {
        method: "POST",
        body: JSON.stringify({
          name: document.getElementById("project-name-input").value,
          description: document.getElementById("project-desc-input").value,
        }),
      });
      document.getElementById("project-form").reset();
      projectModal.hide();
      state.currentProjectId = data.project.id;
      await loadProjects();
      showToast("Projeto criado com sucesso!", "success");
    } catch (err) {
      showToast(err.message, "danger");
    }
  });

  document.getElementById("btn-new-task").addEventListener("click", openCreateTaskModal);

  document.getElementById("task-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const taskId = document.getElementById("task-id-input").value;
    const assigneeVal = document.getElementById("task-assignee-input").value;
    const payload = {
      title: document.getElementById("task-title-input").value,
      description: document.getElementById("task-desc-input").value,
      assignee_id: assigneeVal ? Number(assigneeVal) : null,
    };

    try {
      if (taskId) {
        await api(`/api/tasks/${taskId}`, { method: "PATCH", body: JSON.stringify(payload) });
        showToast("Tarefa atualizada!", "success");
      } else {
        payload.status = document.getElementById("task-status-input").value;
        await api(`/api/projects/${state.currentProjectId}/tasks`, {
          method: "POST",
          body: JSON.stringify(payload),
        });
        showToast("Tarefa criada!", "success");
      }
      taskModal.hide();
      await loadBoard(state.currentProjectId);
      await loadProjects();
    } catch (err) {
      showToast(err.message, "danger");
    }
  });

  els.btnManageMembers.addEventListener("click", () => {
    renderMembersModal();
    membersModal.show();
  });

  document.getElementById("add-member-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await api(`/api/projects/${state.currentProjectId}/members`, {
        method: "POST",
        body: JSON.stringify({
          email: document.getElementById("member-email-input").value,
          role: document.getElementById("member-role-input").value,
        }),
      });
      document.getElementById("add-member-form").reset();
      await loadBoard(state.currentProjectId);
      renderMembersModal();
      showToast("Membro adicionado!", "success");
    } catch (err) {
      showToast(err.message, "danger");
    }
  });

  els.filterSearch.addEventListener("input", () => state.board && renderTasks(state.board.tasks));
  els.filterAssignee.addEventListener("change", () => state.board && renderTasks(state.board.tasks));
}

init();
