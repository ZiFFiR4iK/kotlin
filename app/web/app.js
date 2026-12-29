/* Интерфейс библиотеки: каталог, выдачи, читатели, управление (по ролям). */

const ROLE_LABELS = { ADMIN: "Администратор", LIBRARIAN: "Библиотекарь", READER: "Читатель" };
const STAFF = ["ADMIN", "LIBRARIAN"];

let me = null;
let currentView = "catalog";
let manageTab = "books";

const token = localStorage.getItem("token");
if (!token) location.href = "index.html";

/* ---------- API ---------- */
async function api(path, options = {}) {
  const res = await fetch(path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
      ...(options.headers || {}),
    },
  });
  if (res.status === 401) {
    localStorage.removeItem("token");
    location.href = "index.html";
    throw new Error("Сессия истекла");
  }
  if (res.status === 204) return null;
  const body = await res.json().catch(() => null);
  if (!res.ok) throw new Error(body?.detail || `Ошибка ${res.status}`);
  return body;
}

/* ---------- Утилиты ---------- */
const esc = (s) => String(s ?? "").replace(/[&<>"']/g,
  (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmtDate = (s) => s ? new Date(s).toLocaleDateString("ru-RU") : "—";
const fmtDateTime = (s) => s ? new Date(s).toLocaleString("ru-RU",
  { day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit" }) : "—";
const isOverdue = (loan) => loan.status === "OVERDUE"
  || (loan.status === "ACTIVE" && new Date(loan.dueDate) < new Date());

function bookBadge(b) {
  if (b.hasOverdue) return '<span class="badge badge-red">Просрочка</span>';
  if (b.availableCopies > 0)
    return `<span class="badge badge-green">Доступно: ${b.availableCopies}</span>`;
  return '<span class="badge badge-amber">Все копии на руках</span>';
}
function loanBadge(l) {
  if (l.status === "RETURNED") return '<span class="badge badge-gray">Возвращена</span>';
  if (isOverdue(l)) return '<span class="badge badge-red">Просрочена</span>';
  return '<span class="badge badge-blue">Активна</span>';
}

let toastTimer = null;
function toast(msg, type = "") {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.className = `toast ${type}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.add("hidden"), 3000);
}

/* ---------- Модальные окна ---------- */
function showModal(title, html) {
  document.getElementById("modal-title").textContent = title;
  document.getElementById("modal-body").innerHTML = html;
  document.getElementById("modal-root").classList.remove("hidden");
}
function closeModal() {
  document.getElementById("modal-root").classList.add("hidden");
}
document.getElementById("modal-close").addEventListener("click", closeModal);
document.querySelector(".modal-backdrop").addEventListener("click", closeModal);

/* ---------- Каркас ---------- */
async function init() {
  try {
    me = await api("/api/auth/me");
  } catch { return; }
  document.getElementById("user-name").textContent =
    `${me.firstName} ${me.lastName}`;
  const roleBadge = document.getElementById("user-role");
  roleBadge.textContent = ROLE_LABELS[me.role];
  roleBadge.className = `badge ${me.role === "ADMIN" ? "badge-red" : me.role === "LIBRARIAN" ? "badge-blue" : "badge-gray"}`;

  const items = [["catalog", "📖 Каталог"]];
  if (STAFF.includes(me.role)) {
    items.push(["loans", "🔄 Выдачи"], ["readers", "👥 Читатели"]);
  }
  if (me.role === "READER") items.push(["my", "📋 Мои книги"]);
  if (me.role === "ADMIN") items.push(["manage", "⚙️ Управление"]);

  const nav = document.getElementById("nav");
  nav.innerHTML = items.map(([key, label]) =>
    `<button data-view="${key}">${label}</button>`).join("");
  nav.querySelectorAll("button").forEach((btn) =>
    btn.addEventListener("click", () => showView(btn.dataset.view)));

  showView("catalog");
}

function showView(name) {
  currentView = name;
  document.querySelectorAll("#nav button").forEach((b) =>
    b.classList.toggle("active", b.dataset.view === name));
  const view = document.getElementById("view");
  view.innerHTML = '<p class="empty">Загрузка…</p>';
  ({ catalog: renderCatalog, loans: renderLoans, readers: renderReaders,
     my: renderMy, manage: renderManage }[name])();
}

document.getElementById("logout").addEventListener("click", async () => {
  try { await api("/api/auth/logout", { method: "POST" }); } catch { /* токен и так удалим */ }
  localStorage.removeItem("token");
  location.href = "index.html";
});

/* ---------- Каталог ---------- */
async function renderCatalog() {
  const books = await api("/api/books");
  const view = document.getElementById("view");
  view.innerHTML = `
    <div class="card">
      <h2>Каталог книг</h2>
      <div class="toolbar">
        <input type="search" id="q" placeholder="Поиск по названию или автору…">
        <label><input type="checkbox" id="only-available"> только доступные</label>
      </div>
      <table>
        <thead><tr><th>Название</th><th>Автор</th><th>Категория</th><th>Статус</th><th>На руках</th></tr></thead>
        <tbody id="rows"></tbody>
      </table>
    </div>`;

  const draw = () => {
    const q = document.getElementById("q").value.trim().toLowerCase();
    const only = document.getElementById("only-available").checked;
    const filtered = books.filter((b) =>
      (!q || b.title.toLowerCase().includes(q) || (b.authorName || "").toLowerCase().includes(q))
      && (!only || b.availableCopies > 0));
    document.getElementById("rows").innerHTML = filtered.length
      ? filtered.map((b) => `
        <tr class="clickable" data-id="${b.id}">
          <td><strong>${esc(b.title)}</strong><br><span class="muted">ISBN ${esc(b.isbn)}</span></td>
          <td>${esc(b.authorName || "—")}</td>
          <td>${esc(b.categoryName || "—")}</td>
          <td>${bookBadge(b)}</td>
          <td>${b.activeLoans}</td>
        </tr>`).join("")
      : '<tr><td colspan="5" class="empty">Ничего не найдено</td></tr>';
    document.querySelectorAll("#rows tr.clickable").forEach((tr) =>
      tr.addEventListener("click", () => openBook(Number(tr.dataset.id))));
  };
  document.getElementById("q").addEventListener("input", draw);
  document.getElementById("only-available").addEventListener("change", draw);
  draw();
}

async function openBook(bookId) {
  const b = await api(`/api/books/${bookId}`);
  const staff = STAFF.includes(me.role);
  let loansHtml = "";
  if (staff) {
    const loans = (await api(`/api/loans/book/${bookId}`))
      .filter((l) => l.status !== "RETURNED");
    loansHtml = `
      <h3 style="margin:14px 0 8px">Активные выдачи</h3>
      ${loans.length ? `<table><thead><tr><th>Читатель</th><th>Выдана</th><th>Вернуть до</th><th></th><th></th></tr></thead>
        <tbody>${loans.map((l) => `
          <tr><td>${esc(l.userName)}</td><td>${fmtDate(l.loanDate)}</td>
          <td>${fmtDate(l.dueDate)}</td><td>${loanBadge(l)}</td>
          <td><button class="btn btn-success btn-sm" data-return="${l.id}">Принять возврат</button></td></tr>`).join("")}
        </tbody></table>` : '<p class="muted">Все копии в библиотеке.</p>'}
      <div class="form-actions">
        <button class="btn btn-primary" id="issue-btn" ${b.availableCopies === 0 ? "disabled" : ""}>
          Выдать книгу</button>
      </div>`;
  }
  showModal(esc(b.title), `
    <dl class="detail-list">
      <dt>Автор</dt><dd>${esc(b.authorName || "—")}</dd>
      <dt>Категория</dt><dd>${esc(b.categoryName || "—")}</dd>
      <dt>ISBN</dt><dd>${esc(b.isbn)}</dd>
      <dt>Дата публикации</dt><dd>${fmtDate(b.publicationDate)}</dd>
      <dt>Доступно копий</dt><dd>${b.availableCopies}</dd>
      <dt>Статус</dt><dd>${bookBadge(b)}</dd>
    </dl>${loansHtml}`);

  document.querySelectorAll("[data-return]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      try {
        await api(`/api/loans/${btn.dataset.return}/return`, { method: "POST" });
        toast("Книга принята обратно", "success");
        closeModal();
        showView(currentView);
      } catch (ex) { toast(ex.message, "error"); }
    }));
  const issueBtn = document.getElementById("issue-btn");
  if (issueBtn) issueBtn.addEventListener("click", () => openIssue(b));
}

async function openIssue(book) {
  const users = await api("/api/users");
  const readers = users.filter((u) => u.role === "READER");
  showModal(`Выдача: ${esc(book.title)}`, `
    <form id="issue-form" class="form-grid">
      <label>Читатель
        <select id="issue-user" required>
          ${readers.map((u) => `<option value="${u.id}">${esc(u.firstName)} ${esc(u.lastName)} (${esc(u.email)})</option>`).join("")}
        </select>
      </label>
      <label>Вернуть до (необязательно, по умолчанию +14 дней)
        <input type="datetime-local" id="issue-due">
      </label>
      <div class="form-actions">
        <button type="button" class="btn" id="issue-cancel">Отмена</button>
        <button type="submit" class="btn btn-primary">Выдать</button>
      </div>
    </form>
    ${readers.length === 0 ? '<p class="error">Нет зарегистрированных читателей.</p>' : ""}`);
  document.getElementById("issue-cancel").addEventListener("click", closeModal);
  document.getElementById("issue-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const due = document.getElementById("issue-due").value;
    try {
      await api("/api/loans", {
        method: "POST",
        body: JSON.stringify({
          bookId: book.id,
          userId: Number(document.getElementById("issue-user").value),
          ...(due ? { dueDate: new Date(due).toISOString() } : {}),
        }),
      });
      toast("Книга выдана", "success");
      closeModal();
      showView(currentView);
    } catch (ex) { toast(ex.message, "error"); }
  });
}

/* ---------- Выдачи (персонал) ---------- */
async function renderLoans() {
  const view = document.getElementById("view");
  view.innerHTML = `
    <div class="card">
      <h2>Выдачи книг</h2>
      <div class="toolbar">
        <label><input type="checkbox" id="only-overdue"> только просроченные</label>
      </div>
      <table>
        <thead><tr><th>Книга</th><th>Читатель</th><th>Выдана</th><th>Вернуть до</th><th>Статус</th><th></th></tr></thead>
        <tbody id="loan-rows"></tbody>
      </table>
    </div>`;

  const draw = async () => {
    const only = document.getElementById("only-overdue").checked;
    const loans = await api(only ? "/api/loans/overdue" : "/api/loans");
    const active = loans.filter((l) => l.status !== "RETURNED");
    document.getElementById("loan-rows").innerHTML = active.length
      ? active.map((l) => `
        <tr><td>${esc(l.bookTitle)}</td><td>${esc(l.userName)}</td>
        <td>${fmtDate(l.loanDate)}</td><td>${fmtDate(l.dueDate)}</td>
        <td>${loanBadge(l)}</td>
        <td><button class="btn btn-success btn-sm" data-return="${l.id}">Принять возврат</button></td></tr>`).join("")
      : '<tr><td colspan="6" class="empty">Активных выдач нет</td></tr>';
    document.querySelectorAll("[data-return]").forEach((btn) =>
      btn.addEventListener("click", async () => {
        try {
          await api(`/api/loans/${btn.dataset.return}/return`, { method: "POST" });
          toast("Книга принята обратно", "success");
          draw();
        } catch (ex) { toast(ex.message, "error"); }
      }));
  };
  document.getElementById("only-overdue").addEventListener("change", draw);
  draw();
}

/* ---------- Читатели (персонал) ---------- */
async function renderReaders() {
  const users = await api("/api/users");
  const readers = users.filter((u) => u.role === "READER");
  const view = document.getElementById("view");
  view.innerHTML = `
    <div class="card">
      <h2>Читатели</h2>
      <table>
        <thead><tr><th>Имя</th><th>Email</th><th>Зарегистрирован</th></tr></thead>
        <tbody>${readers.length
          ? readers.map((u) => `
            <tr class="clickable" data-id="${u.id}">
              <td>${esc(u.firstName)} ${esc(u.lastName)}</td>
              <td>${esc(u.email)}</td><td>${fmtDate(u.createdAt)}</td>
            </tr>`).join("")
          : '<tr><td colspan="3" class="empty">Читателей пока нет</td></tr>'}</tbody>
      </table>
    </div>`;
  document.querySelectorAll("tr.clickable").forEach((tr) =>
    tr.addEventListener("click", () => openReader(Number(tr.dataset.id))));
}

async function openReader(userId) {
  const [user, loans] = await Promise.all([
    api(`/api/users/${userId}`),
    api(`/api/loans/user/${userId}`),
  ]);
  const active = loans.filter((l) => l.status !== "RETURNED");
  showModal(`${esc(user.firstName)} ${esc(user.lastName)}`, `
    <dl class="detail-list">
      <dt>Email</dt><dd>${esc(user.email)}</dd>
      <dt>Роль</dt><dd>${ROLE_LABELS[user.role]}</dd>
    </dl>
    <h3 style="margin:14px 0 8px">Книги на руках</h3>
    ${active.length ? `<table><thead><tr><th>Книга</th><th>Вернуть до</th><th></th><th></th></tr></thead>
      <tbody>${active.map((l) => `
        <tr><td>${esc(l.bookTitle)}</td><td>${fmtDate(l.dueDate)}</td>
        <td>${loanBadge(l)}</td>
        <td><button class="btn btn-success btn-sm" data-return="${l.id}">Принять возврат</button></td></tr>`).join("")}
      </tbody></table>` : '<p class="muted">Книг на руках нет.</p>'}`);
  document.querySelectorAll("[data-return]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      try {
        await api(`/api/loans/${btn.dataset.return}/return`, { method: "POST" });
        toast("Книга принята обратно", "success");
        closeModal();
        showView(currentView);
      } catch (ex) { toast(ex.message, "error"); }
    }));
}

/* ---------- Мои книги (читатель) ---------- */
async function renderMy() {
  const loans = await api("/api/loans/my");
  const view = document.getElementById("view");
  view.innerHTML = `
    <div class="card">
      <h2>Мои книги</h2>
      <table>
        <thead><tr><th>Книга</th><th>Выдана</th><th>Вернуть до</th><th>Статус</th></tr></thead>
        <tbody>${loans.length
          ? loans.map((l) => `
            <tr><td>${esc(l.bookTitle)}</td><td>${fmtDate(l.loanDate)}</td>
            <td>${fmtDate(l.dueDate)}</td><td>${loanBadge(l)}</td></tr>`).join("")
          : '<tr><td colspan="4" class="empty">У вас пока нет книг</td></tr>'}</tbody>
      </table>
    </div>`;
}

/* ---------- Управление (админ) ---------- */
const MANAGE_TABS = [["books", "Книги"], ["authors", "Авторы"],
                     ["categories", "Категории"], ["users", "Пользователи"]];

async function renderManage() {
  const view = document.getElementById("view");
  view.innerHTML = `
    <div class="card">
      <div class="toolbar">
        ${MANAGE_TABS.map(([key, label]) =>
          `<button class="btn ${key === manageTab ? "btn-primary" : ""}" data-tab="${key}">${label}</button>`).join("")}
        <span style="flex:1"></span>
        <button class="btn btn-primary" id="create-btn">+ Создать</button>
      </div>
      <div id="manage-table"></div>
    </div>`;
  view.querySelectorAll("[data-tab]").forEach((btn) =>
    btn.addEventListener("click", () => { manageTab = btn.dataset.tab; renderManage(); }));
  document.getElementById("create-btn").addEventListener("click", () => openForm(manageTab, null));

  const data = await api(`/api/${manageTab}`);
  const rows = {
    books: (b) => `<td><strong>${esc(b.title)}</strong></td><td>${esc(b.authorName || "—")}</td>
      <td>${esc(b.categoryName || "—")}</td><td>${b.availableCopies}</td>`,
    authors: (a) => `<td>${esc(a.firstName)} ${esc(a.lastName)}</td><td>${fmtDate(a.birthDate)}</td>`,
    categories: (c) => `<td>${esc(c.name)}</td><td>${esc(c.description || "—")}</td>`,
    users: (u) => `<td>${esc(u.firstName)} ${esc(u.lastName)}</td><td>${esc(u.email)}</td>
      <td><span class="badge badge-blue">${ROLE_LABELS[u.role]}</span></td>`,
  }[manageTab];
  const heads = {
    books: "<th>Название</th><th>Автор</th><th>Категория</th><th>Копий</th>",
    authors: "<th>Имя</th><th>Дата рождения</th>",
    categories: "<th>Название</th><th>Описание</th>",
    users: "<th>Имя</th><th>Email</th><th>Роль</th>",
  }[manageTab];

  document.getElementById("manage-table").innerHTML = `
    <table><thead><tr>${heads}<th></th></tr></thead>
    <tbody>${data.map((item) => `
      <tr>${rows(item)}
      <td style="white-space:nowrap">
        <button class="btn btn-sm" data-edit="${item.id}">Изменить</button>
        <button class="btn btn-danger btn-sm" data-del="${item.id}">Удалить</button>
      </td></tr>`).join("")}</tbody></table>`;

  document.querySelectorAll("[data-edit]").forEach((btn) =>
    btn.addEventListener("click", () =>
      openForm(manageTab, data.find((x) => x.id === Number(btn.dataset.edit)))));
  document.querySelectorAll("[data-del]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      if (!confirm("Удалить запись?")) return;
      try {
        await api(`/api/${manageTab}/${btn.dataset.del}`, { method: "DELETE" });
        toast("Удалено", "success");
        renderManage();
      } catch (ex) { toast(ex.message, "error"); }
    }));
}

async function openForm(kind, item) {
  const isEdit = item !== null;
  let fields = "";
  if (kind === "books") {
    const [authors, categories] = await Promise.all([api("/api/authors"), api("/api/categories")]);
    fields = `
      <label>Название<input id="f-title" required value="${esc(item?.title || "")}"></label>
      <label>ISBN<input id="f-isbn" required value="${esc(item?.isbn || "")}"></label>
      <label>Дата публикации<input type="date" id="f-pub" required value="${item?.publicationDate || ""}"></label>
      <label>Доступно копий<input type="number" id="f-copies" min="1" required value="${item?.availableCopies ?? 1}"></label>
      <label>Автор<select id="f-author">${authors.map((a) =>
        `<option value="${a.id}" ${item?.authorId === a.id ? "selected" : ""}>${esc(a.firstName)} ${esc(a.lastName)}</option>`).join("")}</select></label>
      <label>Категория<select id="f-category">${categories.map((c) =>
        `<option value="${c.id}" ${item?.categoryId === c.id ? "selected" : ""}>${esc(c.name)}</option>`).join("")}</select></label>`;
  } else if (kind === "authors") {
    fields = `
      <label>Имя<input id="f-first" required value="${esc(item?.firstName || "")}"></label>
      <label>Фамилия<input id="f-last" required value="${esc(item?.lastName || "")}"></label>
      <label>Дата рождения<input type="date" id="f-birth" value="${item?.birthDate || ""}"></label>
      <label>Биография<textarea id="f-bio" rows="3">${esc(item?.biography || "")}</textarea></label>`;
  } else if (kind === "categories") {
    fields = `
      <label>Название<input id="f-name" required value="${esc(item?.name || "")}"></label>
      <label>Описание<textarea id="f-desc" rows="3">${esc(item?.description || "")}</textarea></label>`;
  } else {
    fields = `
      <label>Email<input type="email" id="f-email" required value="${esc(item?.email || "")}"></label>
      <label>${isEdit ? "Новый пароль" : "Пароль"}<input type="password" id="f-pass" minlength="6" required></label>
      <label>Имя<input id="f-first" required value="${esc(item?.firstName || "")}"></label>
      <label>Фамилия<input id="f-last" required value="${esc(item?.lastName || "")}"></label>
      <label>Роль<select id="f-role">${Object.entries(ROLE_LABELS).map(([k, v]) =>
        `<option value="${k}" ${item?.role === k ? "selected" : ""}>${v}</option>`).join("")}</select></label>`;
  }

  const titles = { books: "книгу", authors: "автора", categories: "категорию", users: "пользователя" };
  showModal(`${isEdit ? "Изменить" : "Создать"} ${titles[kind]}`, `
    <form id="entity-form" class="form-grid">${fields}
      <div class="form-actions">
        <button type="button" class="btn" id="form-cancel">Отмена</button>
        <button type="submit" class="btn btn-primary">${isEdit ? "Сохранить" : "Создать"}</button>
      </div>
    </form>`);
  document.getElementById("form-cancel").addEventListener("click", closeModal);

  document.getElementById("entity-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const val = (id) => document.getElementById(id).value;
    const bodies = {
      books: () => ({
        title: val("f-title"), isbn: val("f-isbn"), publicationDate: val("f-pub"),
        availableCopies: Number(val("f-copies")),
        authorId: Number(val("f-author")), categoryId: Number(val("f-category")),
      }),
      authors: () => ({
        firstName: val("f-first"), lastName: val("f-last"),
        birthDate: val("f-birth") || null, biography: val("f-bio") || null,
      }),
      categories: () => ({ name: val("f-name"), description: val("f-desc") || null }),
      users: () => ({
        email: val("f-email"), password: val("f-pass"),
        firstName: val("f-first"), lastName: val("f-last"), role: val("f-role"),
      }),
    };
    try {
      await api(`/api/${kind}${isEdit ? `/${item.id}` : ""}`, {
        method: isEdit ? "PUT" : "POST",
        body: JSON.stringify(bodies[kind]()),
      });
      toast(isEdit ? "Сохранено" : "Создано", "success");
      closeModal();
      renderManage();
    } catch (ex) { toast(ex.message, "error"); }
  });
}

init();
