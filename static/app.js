(() => {
  "use strict";

  const state = {
    view: "overview",
    meta: null,
    users: [],
    currentUser: null,
    weights: { content: 0.28, collaborative: 0.24, skill_gap: 0.26, difficulty: 0.12, style: 0.10 },
    recFilters: { domain: "All", difficulty: "All", fmt: "All", search: "", includeCompleted: false },
    catalogTab: "all",
    catalogFilters: { domain: "All", difficulty: "All", search: "" },
    quizState: { domain: "Adaptive Mix", questions: [], answers: {}, result: null },
    chatHistory: [],
    evalK: 5,
    cachedRecs: [],
    cachedEval: null,
  };

  const VIEW_TITLES = {
    overview: ["Overview", "Your personalized AI learning command center"],
    recommendations: ["AI Recommendations Studio", "Tune hybrid engine weights and inspect Explainable AI reasoning"],
    quiz: ["Diagnostic & Adaptive Quiz", "Measures mastery and updates skill probabilities via Bayesian Knowledge Tracing"],
    roadmap: ["Personalized Learning Roadmap", "Prerequisite-aware week-by-week career track schedule"],
    catalog: ["Course Catalog & My Learning", "Explore 42 curated courses, track progress, and rate courses to train CF"],
    advisor: ["AI Study Advisor", "Offline grounded assistant powered by TF-IDF retrieval & your mastery profile"],
    evaluation: ["Model Evaluation & Viva Lab", "Offline benchmarks, K-Means PCA learner clustering & domain similarity heatmap"],
    report: ["Final Year Project Report", "Ready-to-present academic documentation with live evaluation metrics"],
  };

  const $ = (sel, root = document) => root.querySelector(sel);
  const esc = (s) =>
    String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  function initials(name) {
    return (name || "U").split(" ").filter(Boolean).slice(0, 2).map((p) => p[0].toUpperCase()).join("");
  }

  function toast(msg) {
    const host = $("#toastContainer");
    const el = document.createElement("div");
    el.className = "toast";
    el.textContent = msg;
    host.appendChild(el);
    setTimeout(() => el.remove(), 3100);
  }

  function mdLite(text) {
    let html = esc(text)
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/\*(.+?)\*/g, "<em>$1</em>")
      .replace(/`([^`]+)`/g, `<code class="mono" style="background:#eef2ff;color:#3730a3;padding:1px 5px;border-radius:4px;font-size:12px;">$1</code>`);
    const lines = html.split("\n");
    let out = "", inList = false;
    for (const line of lines) {
      if (/^(\-|\d+\.)\s+/.test(line.trim())) {
        if (!inList) { out += "<ul>"; inList = true; }
        out += `<li>${line.trim().replace(/^(\-|\d+\.)\s+/, "")}</li>`;
      } else {
        if (inList) { out += "</ul>"; inList = false; }
        if (line.trim()) out += `<p style="margin:6px 0;">${line}</p>`;
      }
    }
    if (inList) out += "</ul>";
    return out;
  }

  async function api(url, opts = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...opts,
    });
    if (!res.ok) {
      let detail = `Request failed (${res.status})`;
      try { const j = await res.json(); detail = j.detail || detail; } catch {}
      throw new Error(detail);
    }
    return res.json();
  }

  function openModal(html) {
    $("#modalBox").innerHTML = html;
    $("#modalBackdrop").classList.add("open");
  }

  function closeModal() {
    $("#modalBackdrop").classList.remove("open");
  }

  function updateSidebarUser() {
    const u = state.currentUser;
    if (!u) return;
    $("#sidebarAvatar").textContent = initials(u.name);
    $("#sidebarUserName").textContent = u.name;
    $("#sidebarUserRole").textContent = `${u.level} · ${u.learning_style}`;
  }

  function navigate(view) {
    state.view = view;
    document.querySelectorAll(".nav-btn").forEach((b) => b.classList.toggle("active", b.dataset.view === view));
    const [title, sub] = VIEW_TITLES[view] || VIEW_TITLES.overview;
    $("#topbarTitle").textContent = title;
    $("#topbarSubtitle").textContent = sub;
    $("#sidebar").classList.remove("open");
    renderCurrentView();
  }

  async function renderCurrentView() {
    const host = $("#mainContent");
    if (!state.currentUser) return;
    try {
      if (state.view === "overview") await renderOverview(host);
      else if (state.view === "recommendations") await renderRecommendations(host);
      else if (state.view === "quiz") await renderQuiz(host);
      else if (state.view === "roadmap") await renderRoadmap(host);
      else if (state.view === "catalog") await renderCatalog(host);
      else if (state.view === "advisor") renderAdvisor(host);
      else if (state.view === "evaluation") await renderEvaluation(host);
      else if (state.view === "report") await renderReport(host);
    } catch (err) {
      host.innerHTML = `<div class="card" style="border-color:#fecdd3;background:#fff1f2;color:#9f1239;">
        <strong>Error loading view:</strong> ${esc(err.message)}</div>`;
    }
  }

  function domainSlug(domain = "") {
    const d = domain.toLowerCase();
    if (d.includes("artificial")) return "ai";
    if (d.includes("data science")) return "data";
    if (d.includes("web")) return "web";
    if (d.includes("cloud")) return "cloud";
    if (d.includes("cyber")) return "cyber";
    return "corecs";
  }

  function applyTheme(theme) {
    const allowed = ["aurora", "sunset", "ocean", "clean"];
    const t = allowed.includes(theme) ? theme : "aurora";
    document.documentElement.setAttribute("data-theme", t);
    try { localStorage.setItem("edupulse_theme", t); } catch {}
    document.querySelectorAll(".theme-dot").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.setTheme === t);
    });
  }

  // ---------- Reusable Course Card ----------
  function courseCardHtml(c, showXAI = true) {
    const st = c.user_state || {};
    const diffBadge = c.difficulty === "Beginner" ? "badge-emerald" : c.difficulty === "Intermediate" ? "badge-indigo" : "badge-violet";
    const stars = [1, 2, 3, 4, 5].map((n) => `
      <button class="star-btn ${(st.rating || 0) >= n ? "filled" : ""}" data-act="rate" data-cid="${c.id}" data-val="${n}" title="Rate ${n} star${n>1?'s':''}">★</button>
    `).join("");

    const bd = c.breakdown;
    const miniBars = bd ? `
      <div class="mini-bars" title="Hybrid AI score factor breakdown">
        <div class="mini-bar-item"><span class="mini-bar-label">Content</span><div class="mini-bar-track"><div class="mini-bar-fill" style="width:${bd.content}%;background:#4f46e5;"></div></div></div>
        <div class="mini-bar-item"><span class="mini-bar-label">Collab</span><div class="mini-bar-track"><div class="mini-bar-fill" style="width:${bd.collaborative}%;background:#0284c7;"></div></div></div>
        <div class="mini-bar-item"><span class="mini-bar-label">SkillGap</span><div class="mini-bar-track"><div class="mini-bar-fill" style="width:${bd.skill_gap}%;background:#d97706;"></div></div></div>
        <div class="mini-bar-item"><span class="mini-bar-label">DiffFit</span><div class="mini-bar-track"><div class="mini-bar-fill" style="width:${bd.difficulty}%;background:#059669;"></div></div></div>
        <div class="mini-bar-item"><span class="mini-bar-label">Style</span><div class="mini-bar-track"><div class="mini-bar-fill" style="width:${bd.style}%;background:#7c3aed;"></div></div></div>
      </div>` : "";

    return `
      <article class="course-card" data-domain="${domainSlug(c.domain)}">
        <div class="course-card-head">
          <div style="min-width:0;">
            <div class="course-domain">${esc(c.domain)}</div>
            <h3 class="course-title">${esc(c.title)}</h3>
          </div>
          ${c.match_score !== undefined ? `<span class="match-pill" title="Hybrid AI Match Score">${c.match_score}%</span>` : `<span class="badge badge-amber">★ ${c.rating}</span>`}
        </div>

        <p class="course-desc">${esc(c.description)}</p>

        <div class="meta-row">
          <span class="badge ${diffBadge}">${esc(c.difficulty)}</span>
          <span class="badge">${esc(c.format)}</span>
          <span class="badge">${c.duration_hours}h</span>
          ${c.match_score !== undefined ? `<span class="badge">★ ${c.rating}</span>` : ""}
          ${st.completed ? `<span class="badge badge-emerald">✓ Completed</span>` : st.enrolled ? `<span class="badge badge-teal">In Progress</span>` : ""}
        </div>

        ${showXAI && c.reasons && c.reasons.length ? `
          <div class="reason-box">
            <strong>Why AI Recommended This</strong>
            ${esc(c.reasons[0])}
          </div>` : ""}

        ${showXAI ? miniBars : ""}

        <div class="course-actions">
          ${st.completed
            ? `<button class="btn btn-sm" data-act="details" data-cid="${c.id}">Syllabus</button>`
            : st.enrolled
              ? `<button class="btn btn-emerald btn-sm" data-act="complete" data-cid="${c.id}">Mark Complete</button>`
              : `<button class="btn btn-primary btn-sm" data-act="enroll" data-cid="${c.id}">Enroll</button>`}
          <button class="btn btn-sm" data-act="bookmark" data-cid="${c.id}" data-bm="${st.bookmarked ? 0 : 1}">${st.bookmarked ? "Saved" : "Save"}</button>
          ${showXAI && c.breakdown ? `<button class="btn btn-soft btn-sm" data-act="explain" data-cid="${c.id}">Why?</button>` : `<button class="btn btn-sm" data-act="details" data-cid="${c.id}">Details</button>`}
          <div class="star-group" aria-label="Rate course">${stars}</div>
        </div>
      </article>`;
  }

  function wireCourseActions(root, courseList) {
    const map = Object.fromEntries(courseList.map((c) => [c.id, c]));
    root.querySelectorAll("[data-act]").forEach((btn) => {
      btn.addEventListener("click", async (e) => {
        e.stopPropagation();
        const act = btn.dataset.act;
        const cid = btn.dataset.cid;
        const c = map[cid];
        if (!cid) return;

        try {
          if (act === "enroll") {
            await api("/api/interactions", { method: "POST", body: JSON.stringify({ user_id: state.currentUser.id, course_id: cid, enrolled: true }) });
            toast(`Enrolled in ${c?.title || cid}`);
            renderCurrentView();
          } else if (act === "complete") {
            await api("/api/interactions", { method: "POST", body: JSON.stringify({ user_id: state.currentUser.id, course_id: cid, completed: true }) });
            toast(`Completed! Skills updated via BKT.`);
            renderCurrentView();
          } else if (act === "bookmark") {
            const bm = btn.dataset.bm === "1";
            await api("/api/interactions", { method: "POST", body: JSON.stringify({ user_id: state.currentUser.id, course_id: cid, bookmarked: bm }) });
            toast(bm ? "Saved to bookmarks" : "Removed bookmark");
            renderCurrentView();
          } else if (act === "rate") {
            const rating = Number(btn.dataset.val);
            await api("/api/interactions", { method: "POST", body: JSON.stringify({ user_id: state.currentUser.id, course_id: cid, rating }) });
            toast(`Rated ${rating}/5 — Collaborative Filtering updated!`);
            renderCurrentView();
          } else if (act === "explain" || act === "details") {
            if (c) openCourseModal(c);
          }
        } catch (err) {
          toast(err.message);
        }
      });
    });
  }

  function openCourseModal(c) {
    const bd = c.breakdown;
    const rows = bd ? [
      ["Content-Based (TF-IDF Cosine)", bd.content, "#4f46e5", "Matches your interests, track & liked courses"],
      ["Collaborative Filtering (KNN)", bd.collaborative, "#0284c7", "Derived from similar learners' ratings"],
      ["Skill Gap Relevance (BKT)", bd.skill_gap, "#d97706", "Targets weaker or unmastered skills"],
      ["Difficulty & Prereq Fit", bd.difficulty, "#059669", "Matches readiness & completed prerequisites"],
      ["Learning Style Compatibility", bd.style, "#7c3aed", "Aligns with preferred study format"],
    ].map(([label, val, col, hint]) => `
      <div style="margin-bottom:10px;">
        <div style="display:flex;justify-content:space-between;font-size:12.5px;margin-bottom:4px;">
          <span><strong>${label}</strong> <span style="color:#64748b;font-size:11.5px;">— ${hint}</span></span>
          <span class="mono" style="font-weight:700;color:${col};">${val}%</span>
        </div>
        <div class="progress-track"><div class="progress-fill" style="width:${val}%;background:${col};"></div></div>
      </div>`).join("") : "";

    openModal(`
      <div class="modal-head">
        <div>
          <span class="badge badge-indigo">${esc(c.domain)}</span>
          <h2 style="margin:8px 0 4px;font-size:19px;">${esc(c.title)}</h2>
          <div class="meta-row">
            <span class="badge">${esc(c.difficulty)}</span>
            <span class="badge">${esc(c.format)}</span>
            <span class="badge">${c.duration_hours} hours</span>
            <span class="badge">Provider: ${esc(c.provider)}</span>
            ${c.match_score !== undefined ? `<span class="match-pill">${c.match_score}% Match</span>` : ""}
          </div>
        </div>
        <button class="modal-close" id="closeModalBtn">×</button>
      </div>
      <p style="color:#475569;margin-top:0;">${esc(c.description)}</p>
      ${bd ? `<div class="card" style="background:#f8faff;border-color:#e0e7ff;margin:14px 0;padding:14px;">
        <h4 style="margin:0 0 10px;color:#312e81;">Explainable AI (XAI) Factor Breakdown</h4>
        ${rows}
      </div>` : ""}
      ${c.reasons && c.reasons.length ? `<div style="margin-bottom:14px;">
        <h4 style="margin:0 0 6px;font-size:13px;">Recommendation Rationale</h4>
        <ul style="margin:0;padding-left:18px;color:#334155;font-size:13px;">
          ${c.reasons.map((r) => `<li>${esc(r)}</li>`).join("")}
        </ul>
      </div>` : ""}
      <div class="grid-2" style="gap:12px;margin-bottom:14px;">
        <div>
          <h4 style="margin:0 0 6px;font-size:13px;">Skills Covered</h4>
          <div class="meta-row">${(c.skills || []).map((s) => `<span class="badge badge-indigo">${esc(s)}</span>`).join("")}</div>
        </div>
        <div>
          <h4 style="margin:0 0 6px;font-size:13px;">Syllabus Modules</h4>
          <ol style="margin:0;padding-left:18px;font-size:12.5px;color:#475569;">
            ${(c.modules || []).map((m) => `<li>${esc(m)}</li>`).join("")}
          </ol>
        </div>
      </div>
      <div style="display:flex;justify-content:flex-end;gap:8px;padding-top:10px;border-top:1px solid #e4e7f0;">
        <button class="btn" id="closeModalBtn2">Close</button>
      </div>
    `);
    $("#closeModalBtn").onclick = closeModal;
    $("#closeModalBtn2").onclick = closeModal;
  }

  // ---------- VIEW 1: OVERVIEW ----------
  async function renderOverview(host) {
    const d = await api(`/api/users/${state.currentUser.id}/dashboard`);
    state.cachedRecs = d.top_recommendations;
    const first = d.user.name.split(" ")[0];
    const st = d.stats;
    const rm = d.roadmap_summary;

    host.innerHTML = `
      <div class="stack">
        <section class="hero-banner">
          <div>
            <span class="hero-kicker">Hybrid AI Engine Active · ${esc(rm.track_title)}</span>
            <h2>Welcome back, ${esc(first)}!</h2>
            <p>Your personalized recommendations blend TF-IDF content similarity, collaborative peer signals, and Bayesian Knowledge Tracing mastery probabilities to close skill gaps faster.</p>
            <div class="hero-actions">
              <button class="btn btn-white" id="goRecs">Explore AI Picks</button>
              <button class="btn btn-ghost-white" id="goRoadmap">View Roadmap (${rm.completed_count}/${rm.total_courses})</button>
              <button class="btn btn-ghost-white" id="goAdvisor">Ask AI Advisor</button>
            </div>
          </div>
          <div id="heroRadial" style="flex-shrink:0;"></div>
        </section>

        <section class="grid-4">
          <div class="stat-card">
            <div class="stat-top"><span class="stat-label">Courses Completed</span><span class="stat-icon" style="background:#ecfdf5;color:#059669;">✓</span></div>
            <div class="stat-val">${st.completed_courses}</div>
            <div class="stat-foot">${st.enrolled_courses} currently in progress</div>
          </div>
          <div class="stat-card">
            <div class="stat-top"><span class="stat-label">Avg Skill Mastery</span><span class="stat-icon" style="background:#eef2ff;color:#4f46e5;">◈</span></div>
            <div class="stat-val">${st.avg_mastery_pct}%</div>
            <div class="stat-foot">Updated live via BKT model</div>
          </div>
          <div class="stat-card">
            <div class="stat-top"><span class="stat-label">Avg Quiz Score</span><span class="stat-icon" style="background:#e0f2fe;color:#0284c7;">◎</span></div>
            <div class="stat-val">${st.avg_quiz_pct}%</div>
            <div class="stat-foot">${d.quiz_history.length} diagnostic attempt${d.quiz_history.length === 1 ? "" : "s"}</div>
          </div>
          <div class="stat-card">
            <div class="stat-top"><span class="stat-label">Weekly Study Time</span><span class="stat-icon" style="background:#fffbeb;color:#d97706;">⏱</span></div>
            <div class="stat-val">${st.weekly_hours_logged}h</div>
            <div class="stat-foot">${st.streak_days}-day learning streak · Goal ${d.user.weekly_hours}h</div>
          </div>
        </section>

        <section>
          <div class="card-header" style="margin-bottom:12px;">
            <div>
              <h2 class="card-title" style="font-size:16px;">Top AI Recommendations For You</h2>
              <p class="card-desc">Ranked in real time using Hybrid Ensemble scoring with Explainable AI reasons</p>
            </div>
            <button class="btn btn-soft btn-sm" id="seeAllRecs">Tune Weights &amp; View All →</button>
          </div>
          <div class="grid-3" id="overviewRecsGrid">
            ${d.top_recommendations.slice(0, 3).map((c) => courseCardHtml(c, true)).join("")}
          </div>
        </section>

        <section class="grid-2-asym">
          <div class="card">
            <div class="card-header">
              <div>
                <h3 class="card-title">7-Day Learning Activity</h3>
                <p class="card-desc">Logged hours across lessons, quizzes, and labs</p>
              </div>
              <span class="badge badge-indigo">${st.weekly_hours_logged}h this week</span>
            </div>
            <div id="activityChart"></div>
          </div>
          <div class="card">
            <div class="card-header">
              <div>
                <h3 class="card-title">Domain Skill Profile</h3>
                <p class="card-desc">Aggregated BKT mastery across 6 CS domains</p>
              </div>
            </div>
            <div id="radarChart"></div>
          </div>
        </section>

        <section class="grid-2">
          <div class="card">
            <div class="card-header">
              <div>
                <h3 class="card-title">Priority Skill Gaps</h3>
                <p class="card-desc">Skills targeted most heavily by the AI recommender</p>
              </div>
              <button class="btn btn-sm" id="goQuizFromGaps">Boost via Quiz</button>
            </div>
            ${d.weak_skills.length ? d.weak_skills.map((s) => `
              <div style="margin-bottom:11px;">
                <div style="display:flex;justify-content:space-between;font-size:12.5px;margin-bottom:4px;">
                  <strong>${esc(s.skill)}</strong>
                  <span class="mono" style="color:${s.mastery < 35 ? '#e11d48' : '#d97706'};font-weight:700;">${s.mastery}%</span>
                </div>
                <div class="progress-track"><div class="progress-fill ${s.mastery < 35 ? 'rose' : 'amber'}" style="width:${s.mastery}%;"></div></div>
              </div>`).join("") : `<p style="color:#64748b;">Take the Diagnostic Quiz to identify your skill gaps.</p>`}
          </div>

          <div class="card">
            <div class="card-header">
              <div>
                <h3 class="card-title">Recent Learning Events</h3>
                <p class="card-desc">Every action continuously refines your recommendations</p>
              </div>
            </div>
            <div style="display:flex;flex-direction:column;gap:10px;">
              ${d.activity.recent_logs.slice(0, 6).map((l) => `
                <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;padding-bottom:8px;border-bottom:1px solid #f1f5f9;">
                  <div>
                    <div style="font-weight:600;font-size:13px;">${esc(l.label)}</div>
                    <div style="font-size:11px;color:#64748b;">${esc(l.created_at.slice(0, 10))} · ${esc(l.action)}</div>
                  </div>
                  <span class="badge">${l.hours}h</span>
                </div>`).join("")}
            </div>
          </div>
        </section>
      </div>`;

    EduCharts.renderRadial($("#heroRadial"), rm.completion_pct, "Track Goal", 112);
    EduCharts.renderBarChart($("#activityChart"), d.activity.weekly_series, "#4f46e5", "h");
    EduCharts.renderRadar($("#radarChart"), d.domain_mastery);
    wireCourseActions($("#overviewRecsGrid"), d.top_recommendations);

    $("#goRecs").onclick = () => navigate("recommendations");
    $("#seeAllRecs").onclick = () => navigate("recommendations");
    $("#goRoadmap").onclick = () => navigate("roadmap");
    $("#goAdvisor").onclick = () => navigate("advisor");
    $("#goQuizFromGaps").onclick = () => navigate("quiz");
  }

  // ---------- VIEW 2: AI RECOMMENDATIONS STUDIO ----------
  async function fetchRecsData() {
    const f = state.recFilters;
    const w = state.weights;
    const params = new URLSearchParams({
      user_id: state.currentUser.id,
      w_content: w.content,
      w_collab: w.collaborative,
      w_skill_gap: w.skill_gap,
      w_difficulty: w.difficulty,
      w_style: w.style,
      domain: f.domain,
      difficulty: f.difficulty,
      fmt: f.fmt,
      search: f.search,
      include_completed: f.includeCompleted,
      limit: 24,
    });
    return api(`/api/recommendations?${params.toString()}`);
  }

  async function renderRecommendations(host) {
    const data = await fetchRecsData();
    state.cachedRecs = data.items;
    const f = state.recFilters;
    const nw = data.weights;

    const sliderDefs = [
      ["content", "Content (TF-IDF)"],
      ["collaborative", "Collab (KNN)"],
      ["skill_gap", "Skill Gap (BKT)"],
      ["difficulty", "Difficulty Fit"],
      ["style", "Style Match"],
    ];

    host.innerHTML = `
      <div class="stack">
        <div class="card">
          <div class="card-header" style="flex-wrap:wrap;">
            <div>
              <h3 class="card-title">Interactive Hybrid AI Weight Controls</h3>
              <p class="card-desc">Drag sliders to demonstrate live re-ranking during presentation — weights auto-normalize to 100%</p>
            </div>
            <div style="display:flex;gap:6px;flex-wrap:wrap;">
              <button class="btn btn-sm" data-preset="balanced">Balanced</button>
              <button class="btn btn-sm" data-preset="gap">Skill-Gap First</button>
              <button class="btn btn-sm" data-preset="content">Content-Only</button>
              <button class="btn btn-sm" data-preset="collab">Peer Collab</button>
            </div>
          </div>
          <div class="sliders-grid">
            ${sliderDefs.map(([k, lbl]) => `
              <div class="slider-box">
                <div class="slider-head"><span>${lbl}</span><span id="wval-${k}">${Math.round(nw[k] * 100)}%</span></div>
                <input type="range" min="0" max="100" step="5" value="${Math.round(state.weights[k] * 100)}" data-wkey="${k}" />
              </div>`).join("")}
          </div>
        </div>

        <div class="card" style="padding:14px 16px;">
          <div class="filter-bar">
            <input class="input search-input" id="recSearch" placeholder="Semantic AI search (e.g., neural networks, SQL, OWASP, docker)..." value="${esc(f.search)}" />
            <select class="select" id="recDomain">
              <option value="All">All Domains</option>
              ${state.meta.domains.map((d) => `<option value="${esc(d)}" ${f.domain === d ? "selected" : ""}>${esc(d)}</option>`).join("")}
            </select>
            <select class="select" id="recDiff">
              <option value="All">All Levels</option>
              ${state.meta.difficulty_levels.map((lv) => `<option value="${lv}" ${f.difficulty === lv ? "selected" : ""}>${lv}</option>`).join("")}
            </select>
            <select class="select" id="recFmt">
              <option value="All">All Formats</option>
              ${state.meta.learning_styles.map((fm) => `<option value="${fm}" ${f.fmt === fm ? "selected" : ""}>${fm}</option>`).join("")}
            </select>
            <label style="display:flex;align-items:center;gap:6px;font-size:12.5px;color:#475569;cursor:pointer;">
              <input type="checkbox" id="recIncComp" ${f.includeCompleted ? "checked" : ""} /> Include completed
            </label>
          </div>
        </div>

        <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;">
          <div style="font-size:13px;color:#475569;">
            Showing <strong>${data.items.length}</strong> of <strong>${data.total_candidates}</strong> ranked courses ·
            Peer neighborhood: <strong>${data.meta.similar_peers_used} similar learners</strong>
          </div>
          <span class="badge badge-indigo">${esc(data.meta.engine)}</span>
        </div>

        <div class="grid-3" id="recsGrid">
          ${data.items.length
            ? data.items.map((c) => courseCardHtml(c, true)).join("")
            : `<div class="card" style="grid-column:1/-1;text-align:center;color:#64748b;padding:36px;">No courses match these filters. Try broadening your search or clearing filters.</div>`}
        </div>
      </div>`;

    let debounceTimer = null;
    const refreshGrid = async () => {
      const fresh = await fetchRecsData();
      state.cachedRecs = fresh.items;
      sliderDefs.forEach(([k]) => {
        const lbl = $(`#wval-${k}`);
        if (lbl) lbl.textContent = `${Math.round(fresh.weights[k] * 100)}%`;
      });
      const grid = $("#recsGrid");
      if (grid) {
        grid.innerHTML = fresh.items.length
          ? fresh.items.map((c) => courseCardHtml(c, true)).join("")
          : `<div class="card" style="grid-column:1/-1;text-align:center;color:#64748b;padding:36px;">No courses match these filters.</div>`;
        wireCourseActions(grid, fresh.items);
      }
    };

    host.querySelectorAll("input[data-wkey]").forEach((inp) => {
      inp.addEventListener("input", () => {
        state.weights[inp.dataset.wkey] = Number(inp.value) / 100;
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(refreshGrid, 120);
      });
    });

    const presets = {
      balanced: { content: 0.28, collaborative: 0.24, skill_gap: 0.26, difficulty: 0.12, style: 0.10 },
      gap: { content: 0.10, collaborative: 0.10, skill_gap: 0.60, difficulty: 0.12, style: 0.08 },
      content: { content: 0.80, collaborative: 0.05, skill_gap: 0.05, difficulty: 0.05, style: 0.05 },
      collab: { content: 0.10, collaborative: 0.72, skill_gap: 0.08, difficulty: 0.05, style: 0.05 },
    };
    host.querySelectorAll("[data-preset]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.weights = { ...presets[btn.dataset.preset] };
        renderRecommendations(host);
        toast(`Applied ${btn.textContent} preset`);
      });
    });

    $("#recSearch").addEventListener("input", (e) => {
      state.recFilters.search = e.target.value;
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(refreshGrid, 220);
    });
    $("#recDomain").onchange = (e) => { state.recFilters.domain = e.target.value; renderRecommendations(host); };
    $("#recDiff").onchange = (e) => { state.recFilters.difficulty = e.target.value; renderRecommendations(host); };
    $("#recFmt").onchange = (e) => { state.recFilters.fmt = e.target.value; renderRecommendations(host); };
    $("#recIncComp").onchange = (e) => { state.recFilters.includeCompleted = e.target.checked; renderRecommendations(host); };

    wireCourseActions($("#recsGrid"), data.items);
  }

  // ---------- VIEW 3: DIAGNOSTIC QUIZ ----------
  async function loadQuizQuestions(domain) {
    const res = await api(`/api/quiz/questions?domain=${encodeURIComponent(domain)}&user_id=${state.currentUser.id}&count=6`);
    state.quizState = { domain, questions: res.questions, answers: {}, result: null };
  }

  async function renderQuiz(host) {
    if (!state.quizState.questions.length && !state.quizState.result) {
      await loadQuizQuestions(state.quizState.domain);
    }
    const qs = state.quizState;

    if (qs.result) {
      const r = qs.result;
      const deltaBadges = Object.entries(r.skill_updates).map(([sk, d]) => {
        const diff = (d.after - d.before).toFixed(1);
        const pos = Number(diff) >= 0;
        return `<span class="badge ${pos ? 'badge-emerald' : 'badge-rose'}">${esc(sk)}: ${d.before}% → ${d.after}% (${pos ? '+' : ''}${diff}%)</span>`;
      }).join("");

      host.innerHTML = `
        <div class="stack">
          <div class="card" style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:18px;background:linear-gradient(125deg,#eef2ff,#f8faff);border-color:#c7d2fe;">
            <div>
              <span class="badge badge-indigo">BKT Mastery Updated</span>
              <h2 style="margin:8px 0 4px;font-size:22px;">Score: ${r.attempt.correct_answers}/${r.attempt.total_questions} (${r.attempt.score_pct}%)</h2>
              <p style="margin:0 0 10px;color:#475569;font-size:13px;">Your Bayesian Knowledge Tracing skill probabilities were recalculated and recommendations refreshed.</p>
              <div class="meta-row">${deltaBadges}</div>
            </div>
            <button class="btn btn-primary" id="retakeQuizBtn">Take Another Quiz</button>
          </div>

          <div class="card">
            <h3 class="card-title" style="margin-bottom:12px;">Answer Review &amp; Explanations</h3>
            <div class="stack" style="gap:10px;">
              ${r.details.map((d, i) => `
                <div class="quiz-question-card ${d.is_correct ? 'quiz-review-correct' : 'quiz-review-wrong'}">
                  <div style="display:flex;justify-content:space-between;gap:8px;margin-bottom:4px;">
                    <strong>Q${i + 1}. ${esc(d.question)}</strong>
                    <span class="badge ${d.is_correct ? 'badge-emerald' : 'badge-rose'}">${d.is_correct ? 'Correct' : 'Incorrect'}</span>
                  </div>
                  <div style="font-size:12.5px;color:#334155;"><strong>Skill:</strong> ${esc(d.skill)} · ${esc(d.explanation)}</div>
                </div>`).join("")}
            </div>
          </div>

          <section>
            <h3 class="card-title" style="margin-bottom:10px;">Refreshed AI Recommendations Based on This Quiz</h3>
            <div class="grid-3" id="quizNextRecs">
              ${r.recommended_next.slice(0, 3).map((c) => courseCardHtml(c, true)).join("")}
            </div>
          </section>
        </div>`;
      $("#retakeQuizBtn").onclick = async () => {
        await loadQuizQuestions(qs.domain);
        renderQuiz(host);
      };
      wireCourseActions($("#quizNextRecs"), r.recommended_next);
      return;
    }

    host.innerHTML = `
      <div class="stack">
        <div class="card" style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;">
          <div>
            <h3 class="card-title">Select Assessment Mode</h3>
            <p class="card-desc">Adaptive Mix automatically prioritizes questions on your weakest skills</p>
          </div>
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
            <select class="select" id="quizDomainSel">
              ${state.meta.quiz_domains.map((dm) => `<option value="${esc(dm)}" ${qs.domain === dm ? "selected" : ""}>${esc(dm)}</option>`).join("")}
            </select>
            <button class="btn btn-sm" id="loadQuizBtn">Load Questions</button>
          </div>
        </div>

        <div class="stack" style="gap:14px;">
          ${qs.questions.map((q, idx) => `
            <div class="quiz-question-card">
              <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;">
                <span class="badge badge-indigo">Q${idx + 1} · ${esc(q.skill)}</span>
                <span class="badge">${esc(q.difficulty)} · ${esc(q.domain)}</span>
              </div>
              <div style="font-size:14.5px;font-weight:650;">${esc(q.question)}</div>
              <div class="quiz-options">
                ${q.options.map((opt, oi) => `
                  <button class="quiz-opt ${qs.answers[q.id] === oi ? "selected" : ""}" data-qid="${q.id}" data-oi="${oi}">
                    <span class="quiz-opt-letter">${String.fromCharCode(65 + oi)}</span>
                    <span>${esc(opt)}</span>
                  </button>`).join("")}
              </div>
            </div>`).join("")}
        </div>

        <div style="display:flex;justify-content:flex-end;gap:10px;align-items:center;">
          <span style="font-size:12.5px;color:#64748b;" id="quizCountTxt">${Object.keys(qs.answers).length}/${qs.questions.length} answered</span>
          <button class="btn btn-primary" id="submitQuizBtn">Submit &amp; Update Mastery</button>
        </div>
      </div>`;

    $("#loadQuizBtn").onclick = async () => {
      await loadQuizQuestions($("#quizDomainSel").value);
      renderQuiz(host);
    };

    host.querySelectorAll(".quiz-opt").forEach((btn) => {
      btn.addEventListener("click", () => {
        const qid = btn.dataset.qid;
        const oi = Number(btn.dataset.oi);
        qs.answers[qid] = oi;
        btn.parentElement.querySelectorAll(".quiz-opt").forEach((b) => b.classList.remove("selected"));
        btn.classList.add("selected");
        $("#quizCountTxt").textContent = `${Object.keys(qs.answers).length}/${qs.questions.length} answered`;
      });
    });

    $("#submitQuizBtn").onclick = async () => {
      if (!Object.keys(qs.answers).length) return toast("Please answer at least one question.");
      const res = await api("/api/quiz/submit", {
        method: "POST",
        body: JSON.stringify({ user_id: state.currentUser.id, domain: qs.domain, answers: qs.answers }),
      });
      qs.result = res;
      toast("Quiz scored! Skill mastery probabilities updated.");
      renderQuiz(host);
    };
  }

  // ---------- VIEW 4: LEARNING ROADMAP ----------
  async function renderRoadmap(host) {
    const rm = await api(`/api/roadmap/${state.currentUser.id}`);
    host.innerHTML = `
      <div class="stack">
        <div class="card" style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:18px;">
          <div style="max-width:650px;">
            <span class="badge badge-indigo">Target Career Track</span>
            <h2 style="margin:6px 0 4px;font-size:21px;">${esc(rm.track.title)}</h2>
            <p style="margin:0;color:#475569;font-size:13.5px;">${esc(rm.track.description)}</p>
            <div class="meta-row" style="margin-top:10px;">
              <span class="badge">Paced at ${rm.weekly_hours} hrs/week</span>
              <span class="badge">Est. ${rm.estimated_weeks} weeks total</span>
              <span class="badge badge-emerald">${rm.completed_count}/${rm.total_courses} Completed</span>
              <span class="badge">${rm.total_hours} total hours</span>
            </div>
          </div>
          <div style="display:flex;align-items:center;gap:14px;">
            <div id="roadmapRadial"></div>
            <button class="btn btn-sm" id="changeTrackBtn">Switch Track</button>
          </div>
        </div>

        <div class="grid-2-asym">
          <div class="card">
            <h3 class="card-title" style="margin-bottom:16px;">Prerequisite-Ordered Curriculum Path</h3>
            <div class="timeline">
              ${rm.milestones.map((m) => `
                <div class="milestone ${m.status}">
                  <div class="milestone-dot">${m.status === "completed" ? "✓" : m.step}</div>
                  <div style="min-width:0;flex:1;">
                    <div class="meta-row" style="margin-bottom:4px;">
                      <span class="badge badge-indigo">${esc(m.week_label)}</span>
                      <span class="badge ${m.status === 'completed' ? 'badge-emerald' : m.status === 'in_progress' ? 'badge-teal' : m.status === 'ready' ? 'badge-amber' : ''}">
                        ${m.status === "completed" ? "Completed" : m.status === "in_progress" ? "In Progress" : m.status === "ready" ? "Ready to Start" : "Prereqs Pending"}
                      </span>
                      <span class="badge">${m.duration_hours}h · ${esc(m.format)}</span>
                    </div>
                    <div style="font-weight:720;font-size:14.5px;margin-bottom:3px;">${esc(m.title)}</div>
                    <div style="font-size:12px;color:#64748b;">Skills: ${m.skills.map(esc).join(" · ")}</div>
                    ${m.prerequisites.length ? `<div style="font-size:11.5px;color:#64748b;margin-top:4px;">Prerequisites: ${m.prerequisites.map((p) => `${p.done ? "✓" : "○"} ${esc(p.title)}`).join(", ")}</div>` : ""}
                  </div>
                  <div style="display:flex;flex-direction:column;gap:6px;align-items:flex-end;">
                    <span class="mono" style="font-size:11.5px;color:#475569;">Readiness ${m.skill_readiness_pct}%</span>
                    ${m.status === "completed"
                      ? `<span class="badge badge-emerald">Done</span>`
                      : m.status === "in_progress"
                        ? `<button class="btn btn-emerald btn-sm" data-rm-complete="${m.course_id}">Complete</button>`
                        : `<button class="btn btn-primary btn-sm" data-rm-enroll="${m.course_id}">Start</button>`}
                  </div>
                </div>`).join("")}
            </div>
          </div>

          <div class="card">
            <h3 class="card-title" style="margin-bottom:4px;">Target Skill Readiness</h3>
            <p class="card-desc" style="margin-bottom:14px;">Sorted from highest gap to strongest competency</p>
            ${rm.target_skill_status.map((s) => `
              <div style="margin-bottom:12px;">
                <div style="display:flex;justify-content:space-between;font-size:12.5px;margin-bottom:4px;">
                  <strong>${esc(s.skill)}</strong>
                  <span class="mono" style="font-weight:700;color:${s.mastery >= 70 ? '#059669' : s.mastery >= 40 ? '#4f46e5' : '#e11d48'};">${s.mastery}%</span>
                </div>
                <div class="progress-track">
                  <div class="progress-fill ${s.mastery >= 70 ? 'emerald' : s.mastery >= 40 ? '' : 'rose'}" style="width:${s.mastery}%;"></div>
                </div>
              </div>`).join("")}
          </div>
        </div>
      </div>`;

    EduCharts.renderRadial($("#roadmapRadial"), rm.completion_pct, "Done", 96, "#059669", "#e2e8f0", "#0f172a");
    $("#changeTrackBtn").onclick = openPreferencesModal;

    host.querySelectorAll("[data-rm-enroll]").forEach((b) => {
      b.onclick = async () => {
        await api("/api/interactions", { method: "POST", body: JSON.stringify({ user_id: state.currentUser.id, course_id: b.dataset.rmEnroll, enrolled: true }) });
        toast("Course started!");
        renderRoadmap(host);
      };
    });
    host.querySelectorAll("[data-rm-complete]").forEach((b) => {
      b.onclick = async () => {
        await api("/api/interactions", { method: "POST", body: JSON.stringify({ user_id: state.currentUser.id, course_id: b.dataset.rmComplete, completed: true }) });
        toast("Milestone completed! BKT mastery updated.");
        renderRoadmap(host);
      };
    });
  }

  // ---------- VIEW 5: COURSE CATALOG ----------
  async function renderCatalog(host) {
    const res = await api(`/api/courses?user_id=${state.currentUser.id}`);
    const cf = state.catalogFilters;
    let items = res.courses;

    if (state.catalogTab === "enrolled") items = items.filter((c) => c.user_state.enrolled && !c.user_state.completed);
    else if (state.catalogTab === "completed") items = items.filter((c) => c.user_state.completed);
    else if (state.catalogTab === "bookmarked") items = items.filter((c) => c.user_state.bookmarked);

    if (cf.domain !== "All") items = items.filter((c) => c.domain === cf.domain);
    if (cf.difficulty !== "All") items = items.filter((c) => c.difficulty === cf.difficulty);
    if (cf.search.trim()) {
      const q = cf.search.toLowerCase();
      items = items.filter((c) =>
        c.title.toLowerCase().includes(q) ||
        c.description.toLowerCase().includes(q) ||
        c.skills.some((s) => s.toLowerCase().includes(q))
      );
    }

    host.innerHTML = `
      <div class="stack">
        <div class="card" style="padding:14px 16px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;">
          <div class="tabs-inline">
            ${[["all", "All Courses"], ["enrolled", "Enrolled"], ["completed", "Completed"], ["bookmarked", "Saved"]].map(([k, lbl]) => `
              <button class="tab-btn ${state.catalogTab === k ? "active" : ""}" data-ctab="${k}">${lbl}</button>`).join("")}
          </div>
          <div class="filter-bar" style="flex:1;justify-content:flex-end;">
            <input class="input" id="catSearch" style="min-width:200px;" placeholder="Filter by title or skill..." value="${esc(cf.search)}" />
            <select class="select" id="catDomain">
              <option value="All">All Domains</option>
              ${state.meta.domains.map((d) => `<option value="${esc(d)}" ${cf.domain === d ? "selected" : ""}>${esc(d)}</option>`).join("")}
            </select>
            <select class="select" id="catDiff">
              <option value="All">All Levels</option>
              ${state.meta.difficulty_levels.map((lv) => `<option value="${lv}" ${cf.difficulty === lv ? "selected" : ""}>${lv}</option>`).join("")}
            </select>
          </div>
        </div>
        <div style="font-size:12.5px;color:#64748b;">Displaying <strong>${items.length}</strong> of ${res.courses.length} courses. Ratings you give immediately train User-User Collaborative Filtering.</div>
        <div class="grid-3" id="catGrid">
          ${items.length ? items.map((c) => courseCardHtml(c, false)).join("") : `<div class="card" style="grid-column:1/-1;text-align:center;color:#64748b;padding:34px;">No courses in this list yet.</div>`}
        </div>
      </div>`;

    host.querySelectorAll("[data-ctab]").forEach((b) => {
      b.onclick = () => { state.catalogTab = b.dataset.ctab; renderCatalog(host); };
    });
    $("#catDomain").onchange = (e) => { state.catalogFilters.domain = e.target.value; renderCatalog(host); };
    $("#catDiff").onchange = (e) => { state.catalogFilters.difficulty = e.target.value; renderCatalog(host); };
    $("#catSearch").oninput = (e) => { state.catalogFilters.search = e.target.value; renderCatalog(host); };
    wireCourseActions($("#catGrid"), items);
  }

  // ---------- VIEW 6: AI STUDY ADVISOR ----------
  function renderAdvisor(host) {
    if (!state.chatHistory.length) {
      state.chatHistory.push({
        role: "bot",
        text: `Hi **${state.currentUser.name.split(" ")[0]}**! I'm your **EduPulse AI Study Advisor** (100% offline, grounded in your SQLite mastery profile, roadmap, and TF-IDF course search).\n\nAsk me about your **skill gaps**, a **weekly study plan**, **why a course was recommended**, any **topic** (like *transformers* or *docker*), or **how the AI algorithms work** for your viva!`,
        courses: [],
      });
    }

    const chips = [
      "What should I learn next?",
      "What are my skill gaps?",
      "Make a study plan",
      "Why was #1 recommended?",
      "Recommend courses on NLP & transformers",
      "How does the AI engine work?",
    ];

    host.innerHTML = `
      <div class="chat-shell">
        <div class="chat-messages" id="chatMessages">
          ${state.chatHistory.map((m) => `
            <div class="msg ${m.role === "user" ? "msg-user" : "msg-bot"}">
              ${m.role === "user" ? esc(m.text) : mdLite(m.text)}
              ${m.courses && m.courses.length ? `
                <div style="display:flex;flex-direction:column;gap:7px;margin-top:10px;">
                  ${m.courses.map((c) => `
                    <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;background:#f8faff;border:1px solid #e0e7ff;border-radius:9px;padding:8px 11px;">
                      <div>
                        <div style="font-weight:700;font-size:12.5px;color:#1e1b4b;">${esc(c.title)}</div>
                        <div style="font-size:11px;color:#64748b;">${esc(c.difficulty)} · ${c.duration_hours}h · ${esc(c.format)}</div>
                      </div>
                      <span class="match-pill" style="font-size:11px;padding:3px 8px;">${c.match_score}%</span>
                    </div>`).join("")}
                </div>` : ""}
            </div>`).join("")}
        </div>
        <div class="chat-chips">
          ${chips.map((ch) => `<button class="chip" data-chip="${esc(ch)}">${esc(ch)}</button>`).join("")}
        </div>
        <form class="chat-input-bar" id="chatForm">
          <input class="input" id="chatInput" style="flex:1;" placeholder="Ask your AI Study Advisor..." autocomplete="off" />
          <button class="btn btn-primary" type="submit">Send</button>
        </form>
      </div>`;

    const msgs = $("#chatMessages");
    msgs.scrollTop = msgs.scrollHeight;

    const sendQuestion = async (q) => {
      if (!q.trim()) return;
      state.chatHistory.push({ role: "user", text: q.trim(), courses: [] });
      renderAdvisor(host);
      try {
        const res = await api("/api/advisor", {
          method: "POST",
          body: JSON.stringify({ user_id: state.currentUser.id, question: q.trim() }),
        });
        state.chatHistory.push({ role: "bot", text: res.reply, courses: res.suggested_courses || [] });
      } catch (err) {
        state.chatHistory.push({ role: "bot", text: `Error: ${err.message}`, courses: [] });
      }
      renderAdvisor(host);
    };

    host.querySelectorAll("[data-chip]").forEach((b) => (b.onclick = () => sendQuestion(b.dataset.chip)));
    $("#chatForm").onsubmit = (e) => {
      e.preventDefault();
      const val = $("#chatInput").value;
      $("#chatInput").value = "";
      sendQuestion(val);
    };
  }

  // ---------- VIEW 7: MODEL EVALUATION & VIVA LAB ----------
  async function renderEvaluation(host) {
    const [ev, cl, hm] = await Promise.all([
      api(`/api/analytics/evaluation?k=${state.evalK}`),
      api("/api/analytics/clusters?k=4"),
      api("/api/analytics/similarity-matrix"),
    ]);
    state.cachedEval = ev;

    host.innerHTML = `
      <div class="stack">
        <div class="card" style="padding:16px 20px;">
          <div class="card-header" style="margin-bottom:10px;">
            <div>
              <h3 class="card-title">System Architecture Pipeline</h3>
              <p class="card-desc">End-to-end data flow of the Intelligent Learning Recommendation System</p>
            </div>
            <div style="display:flex;align-items:center;gap:8px;">
              <label style="font-size:12px;font-weight:650;color:#475569;">Evaluate Top-K:</label>
              <select class="select" id="evalKSel" style="padding:5px 9px;">
                ${[3, 5, 8].map((k) => `<option value="${k}" ${state.evalK === k ? "selected" : ""}>K = ${k}</option>`).join("")}
              </select>
            </div>
          </div>
          <div class="arch-flow">
            <div class="arch-node"><strong>1. Learner Telemetry</strong><span>Ratings, Quizzes, Bookmarks, Track</span></div>
            <div class="arch-node"><strong>2. SQLite + BKT</strong><span>Persistent Profile &amp; Skill Mastery</span></div>
            <div class="arch-node"><strong>3. TF-IDF + KNN CF</strong><span>Content &amp; Collaborative Signals</span></div>
            <div class="arch-node"><strong>4. Hybrid Ranker</strong><span>Tunable Weights + K-Means Clusters</span></div>
            <div class="arch-node"><strong>5. XAI &amp; Roadmap</strong><span>Rationale, Scores &amp; Adaptive Path</span></div>
          </div>
        </div>

        <section class="grid-4">
          <div class="stat-card"><div class="stat-label">Total Learners</div><div class="stat-val">${ev.total_users}</div><div class="stat-foot">${ev.evaluated_users} evaluated in holdout</div></div>
          <div class="stat-card"><div class="stat-label">Catalog Courses</div><div class="stat-val">${ev.total_courses}</div><div class="stat-foot">Across 6 CS/Engineering domains</div></div>
          <div class="stat-card"><div class="stat-label">Interactions</div><div class="stat-val">${ev.total_interactions}</div><div class="stat-foot">Ratings, enrollments &amp; completions</div></div>
          <div class="stat-card"><div class="stat-label">Matrix Sparsity</div><div class="stat-val">${ev.matrix_sparsity_pct}%</div><div class="stat-foot">Realistic sparse RS benchmark</div></div>
        </section>

        <div class="card">
          <div class="card-header">
            <div>
              <h3 class="card-title">Algorithm Benchmark Comparison (Top-${ev.k})</h3>
              <p class="card-desc">${esc(ev.methodology)} — computed live on current SQLite dataset</p>
            </div>
          </div>
          <div id="evalBarChart"></div>
          <div class="table-wrap" style="margin-top:14px;">
            <table>
              <thead>
                <tr>
                  <th>Model</th><th>Precision@${ev.k}</th><th>Recall@${ev.k}</th><th>F1@${ev.k}</th><th>NDCG@${ev.k}</th><th>Hit Rate@${ev.k}</th><th>Coverage</th>
                </tr>
              </thead>
              <tbody>
                ${ev.models.map((m) => `
                  <tr class="${m.model.includes('Hybrid') ? 'highlight-row' : ''}">
                    <td>${esc(m.model)} ${m.model.includes('Hybrid') ? '<span class="badge badge-indigo">Ours</span>' : ''}</td>
                    <td class="mono">${m.precision_at_k}%</td>
                    <td class="mono">${m.recall_at_k}%</td>
                    <td class="mono">${m.f1_at_k}%</td>
                    <td class="mono">${m.ndcg_at_k}%</td>
                    <td class="mono">${m.hit_rate_at_k}%</td>
                    <td class="mono">${m.coverage}%</td>
                  </tr>`).join("")}
              </tbody>
            </table>
          </div>
        </div>

        <section class="grid-2">
          <div class="card">
            <div class="card-header">
              <div>
                <h3 class="card-title">K-Means Learner Clustering (PCA 2D)</h3>
                <p class="card-desc">k = ${cl.k} clusters · Explained variance: ${cl.explained_variance_pct}% (outlined dot = You)</p>
              </div>
            </div>
            <div id="clusterChart"></div>
          </div>
          <div class="card">
            <div class="card-header">
              <div>
                <h3 class="card-title">Domain TF-IDF Cosine Similarity</h3>
                <p class="card-desc">Pairwise semantic overlap between curriculum centroids</p>
              </div>
            </div>
            <div id="heatmapChart"></div>
          </div>
        </section>
      </div>`;

    EduCharts.renderGroupedModelsChart($("#evalBarChart"), ev.models);
    EduCharts.renderClusterScatter($("#clusterChart"), cl, state.currentUser.id);
    EduCharts.renderHeatmap($("#heatmapChart"), hm);
    $("#evalKSel").onchange = (e) => { state.evalK = Number(e.target.value); renderEvaluation(host); };
  }

  // ---------- VIEW 8: FINAL YEAR PROJECT REPORT ----------
  async function renderReport(host) {
    const ev = state.cachedEval || (await api(`/api/analytics/evaluation?k=5`));
    state.cachedEval = ev;
    const hyb = ev.models.find((m) => m.model.includes("Hybrid")) || ev.models[ev.models.length - 1];
    const pop = ev.models[0];

    host.innerHTML = `
      <div style="display:flex;justify-content:flex-end;gap:10px;margin-bottom:14px;" class="no-print">
        <button class="btn btn-primary" onclick="window.print()">Print / Save as PDF</button>
      </div>
      <article class="report-doc">
        <div style="text-align:center;margin-bottom:24px;padding-bottom:18px;border-bottom:2px solid #e4e7f0;">
          <span class="badge badge-indigo">Final Year Project Documentation</span>
          <h1 style="margin-top:10px;">Intelligent Learning Recommendation System Using Artificial Intelligence</h1>
          <p style="margin:4px 0 0;color:#64748b;">Platform Name: <strong>EduPulse AI</strong> · Full-Stack Hybrid ML Web Application (FastAPI + scikit-learn + SQLite)</p>
        </div>

        <h2>1. Abstract</h2>
        <p>Online learners frequently suffer from information overload and rigid, one-size-fits-all curricula that ignore prior knowledge, learning styles, and career objectives. <strong>EduPulse AI</strong> addresses this challenge by designing and implementing an end-to-end <em>Intelligent Learning Recommendation System</em> combining Content-Based Filtering (TF-IDF with Cosine Similarity), User-User Collaborative Filtering (mean-centered KNN), Bayesian Knowledge Tracing (BKT) for dynamic skill mastery modeling, and K-Means learner clustering. Unlike black-box recommenders, every suggestion exposes an Explainable AI (XAI) rationale and exact factor breakdown alongside a prerequisite-ordered career roadmap and live offline evaluation dashboard.</p>

        <h2>2. Problem Statement &amp; Objectives</h2>
        <ul>
          <li><strong>Problem:</strong> Static course catalogs fail to adapt to evolving student competency, causing skill gaps, high dropout rates, and inefficient study sequences.</li>
          <li><strong>Objective 1:</strong> Engineer a Hybrid AI recommendation engine combining semantic content signals, peer interaction patterns, skill-gap targeting, difficulty readiness, and learning format preferences.</li>
          <li><strong>Objective 2:</strong> Implement adaptive diagnostic assessments using BKT-inspired posterior updates to continuously quantify mastery per skill.</li>
          <li><strong>Objective 3:</strong> Deliver transparency through Explainable AI (XAI) breakdowns and live interactive weight tuning.</li>
          <li><strong>Objective 4:</strong> Validate recommendation quality quantitatively via holdout evaluation metrics (Precision@K, Recall@K, F1@K, NDCG@K, Hit Rate@K, Catalog Coverage).</li>
        </ul>

        <h2>3. Proposed Methodology &amp; Algorithms</h2>
        <ul>
          <li><strong>Content-Based Filtering:</strong> Course titles, domains, skills, tags, and descriptions are converted into weighted bi-gram TF-IDF vectors (<code>scikit-learn</code>). Learner profiles blend stated goals with positively interacted courses via Cosine Similarity.</li>
          <li><strong>Collaborative Filtering:</strong> A sparse user-item matrix is constructed from explicit 1–5 star ratings and implicit signals (enrollments, completions, bookmarks). Cosine similarity with co-rating shrinkage identifies top-K similar peers to predict affinity on unseen courses.</li>
          <li><strong>Bayesian Knowledge Tracing (BKT):</strong> Each quiz answer updates skill mastery probability <code>P(L<sub>t</sub>)</code> with slip (0.10), guess (0.22), and learning transition (0.18) parameters.</li>
          <li><strong>K-Means Clustering &amp; PCA:</strong> Learners are segmented into interpretable archetypes over normalized domain vectors and projected to 2D via PCA.</li>
          <li><strong>Hybrid Ranking Formula:</strong> <code>Score = w₁·Content + w₂·Collab + w₃·SkillGap + w₄·DifficultyFit + w₅·StyleMatch</code>, where weights are normalized to sum to 1.0 and adjustable live in the UI.</li>
        </ul>

        <h2>4. System Architecture &amp; Technology Stack</h2>
        <div class="arch-flow">
          <div class="arch-node"><strong>Frontend UI</strong><span>HTML5, CSS3, ES6 SPA, Native SVG Charts</span></div>
          <div class="arch-node"><strong>REST API</strong><span>FastAPI + Pydantic + OpenAPI (/docs)</span></div>
          <div class="arch-node"><strong>ML Engine</strong><span>scikit-learn, NumPy, SciPy (TF-IDF, KNN, K-Means)</span></div>
          <div class="arch-node"><strong>Mastery Engine</strong><span>BKT Updater + Topological Roadmap</span></div>
          <div class="arch-node"><strong>Persistence</strong><span>SQLite Relational DB (6 normalized tables)</span></div>
        </div>

        <h2>5. Database Schema (SQLite)</h2>
        <ul>
          <li><code>users</code> — Account profile, hashed credentials (PBKDF2-SHA256 + random salt), level, learning style, weekly hours, career track, and interests.</li>
          <li><code>courses</code> — 42 curated courses across 6 domains with skills, prerequisites, tags, modules, duration, format, and ratings.</li>
          <li><code>interactions</code> — Composite key <code>(user_id, course_id)</code> storing enrollment, completion, bookmark, progress %, and 1–5 star rating.</li>
          <li><code>skill_mastery</code> — Dynamic BKT mastery probability, attempts, and correct counts per <code>(user_id, skill)</code>.</li>
          <li><code>quiz_attempts</code> — Timestamped diagnostic quiz scores and detailed answer review logs.</li>
          <li><code>activity_logs</code> — Rolling study telemetry powering 7-day analytics.</li>
        </ul>

        <h2>6. Key REST API Endpoints</h2>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Method</th><th>Endpoint</th><th>Purpose</th></tr></thead>
            <tbody>
              <tr><td class="mono">GET</td><td class="mono">/api/recommendations</td><td>Hybrid AI ranked recommendations with tunable weights &amp; XAI</td></tr>
              <tr><td class="mono">POST</td><td class="mono">/api/interactions</td><td>Enroll, bookmark, complete, or rate courses (live CF feedback)</td></tr>
              <tr><td class="mono">GET/POST</td><td class="mono">/api/quiz/questions, /submit</td><td>Adaptive quiz retrieval and BKT skill mastery update</td></tr>
              <tr><td class="mono">GET</td><td class="mono">/api/roadmap/{user_id}</td><td>Topological prerequisite-aware weekly career roadmap</td></tr>
              <tr><td class="mono">GET</td><td class="mono">/api/analytics/evaluation</td><td>Live holdout benchmark (P@K, R@K, F1@K, NDCG@K, Coverage)</td></tr>
              <tr><td class="mono">POST</td><td class="mono">/api/advisor</td><td>Grounded offline AI Study Advisor using TF-IDF &amp; user state</td></tr>
            </tbody>
          </table>
        </div>

        <h2>7. Experimental Evaluation Results (Live Snapshot)</h2>
        <p>Using holdout evaluation (2 withheld positive items per learner across <strong>${ev.evaluated_users}</strong> active profiles, sparsity <strong>${ev.matrix_sparsity_pct}%</strong>), the Hybrid AI Ensemble achieves <strong>${hyb.precision_at_k}% Precision@${ev.k}</strong>, <strong>${hyb.ndcg_at_k}% NDCG@${ev.k}</strong>, and <strong>${hyb.coverage}% Catalog Coverage</strong> compared to <strong>${pop.ndcg_at_k}% NDCG@${ev.k}</strong> for the Popularity Baseline.</p>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Algorithm</th><th>P@${ev.k}</th><th>R@${ev.k}</th><th>F1@${ev.k}</th><th>NDCG@${ev.k}</th><th>Hit@${ev.k}</th><th>Coverage</th></tr></thead>
            <tbody>
              ${ev.models.map((m) => `
                <tr class="${m.model.includes('Hybrid') ? 'highlight-row' : ''}">
                  <td>${esc(m.model)}</td>
                  <td class="mono">${m.precision_at_k}%</td><td class="mono">${m.recall_at_k}%</td>
                  <td class="mono">${m.f1_at_k}%</td><td class="mono">${m.ndcg_at_k}%</td>
                  <td class="mono">${m.hit_rate_at_k}%</td><td class="mono">${m.coverage}%</td>
                </tr>`).join("")}
            </tbody>
          </table>
        </div>

        <h2>8. Limitations &amp; Future Scope</h2>
        <ul>
          <li>Replace TF-IDF bag-of-words with dense neural embeddings (Sentence-BERT) for deeper semantic matching across multilingual resources.</li>
          <li>Extend collaborative filtering with implicit feedback matrix factorization (ALS / Neural Collaborative Filtering) at large-scale enrollment volume.</li>
          <li>Integrate LMS standards (LTI 1.3 / SCORM), spaced-repetition flashcards, and automated PDF certificate generation.</li>
        </ul>
      </article>`;
  }

  // ---------- MODALS: USER SWITCHER / AUTH & PREFERENCES ----------
  function openUserSwitcherModal() {
    openModal(`
      <div class="modal-head">
        <div>
          <h2 style="margin:0;font-size:18px;">Learner Profiles &amp; Account</h2>
          <p style="margin:2px 0 0;font-size:12.5px;color:#64748b;">Switch demo personas instantly or register a brand-new student account</p>
        </div>
        <button class="modal-close" id="mClose">×</button>
      </div>
      <div class="tabs-inline" style="margin-bottom:14px;">
        <button class="tab-btn active" data-atab="switch">Switch Demo Profile</button>
        <button class="tab-btn" data-atab="login">Sign In</button>
        <button class="tab-btn" data-atab="register">Create Student</button>
      </div>
      <div id="authTabBody"></div>
    `);
    $("#mClose").onclick = closeModal;

    const renderTab = (tab) => {
      const body = $("#authTabBody");
      if (tab === "switch") {
        body.innerHTML = `<div class="stack" style="gap:9px;">
          ${state.users.map((u) => `
            <button class="user-pill" style="padding:12px;border:1px solid ${u.id === state.currentUser?.id ? '#4f46e5' : '#e4e7f0'};background:${u.id === state.currentUser?.id ? '#eef2ff' : '#fff'};" data-pick-uid="${u.id}">
              <div class="avatar">${initials(u.name)}</div>
              <div class="user-pill-info">
                <div class="user-pill-name">${esc(u.name)} ${u.id === state.currentUser?.id ? '<span class="badge badge-indigo">Active</span>' : ''}</div>
                <div class="user-pill-role">${esc(u.persona)} · ${esc(u.level)} · ${esc(u.learning_style)}</div>
              </div>
            </button>`).join("")}
        </div>`;
        body.querySelectorAll("[data-pick-uid]").forEach((b) => {
          b.onclick = () => {
            state.currentUser = state.users.find((x) => x.id === b.dataset.pickUid);
            state.chatHistory = [];
            state.quizState = { domain: "Adaptive Mix", questions: [], answers: {}, result: null };
            updateSidebarUser();
            closeModal();
            toast(`Switched profile to ${state.currentUser.name}`);
            renderCurrentView();
          };
        });
      } else if (tab === "login") {
        body.innerHTML = `
          <form id="loginForm" class="stack" style="gap:11px;">
            <div class="field"><label>Email</label><input class="input" name="email" type="email" required placeholder="aarav@edupulse.edu" /></div>
            <div class="field"><label>Password (demo accounts use: demo)</label><input class="input" name="password" type="password" required /></div>
            <button class="btn btn-primary" type="submit">Sign In</button>
          </form>`;
        $("#loginForm").onsubmit = async (e) => {
          e.preventDefault();
          const fd = new FormData(e.target);
          try {
            const res = await api("/api/auth/login", { method: "POST", body: JSON.stringify(Object.fromEntries(fd)) });
            state.currentUser = res.user;
            state.chatHistory = [];
            updateSidebarUser();
            closeModal();
            toast(`Welcome back, ${res.user.name}!`);
            renderCurrentView();
          } catch (err) { toast(err.message); }
        };
      } else {
        body.innerHTML = `
          <form id="regForm" class="stack" style="gap:11px;">
            <div class="form-grid">
              <div class="field"><label>Full Name</label><input class="input" name="name" required placeholder="e.g., Kavya Menon" /></div>
              <div class="field"><label>Email</label><input class="input" name="email" type="email" required placeholder="kavya@college.edu" /></div>
              <div class="field"><label>Password</label><input class="input" name="password" type="password" required minlength="3" /></div>
              <div class="field"><label>Weekly Study Hours</label><input class="input" name="weekly_hours" type="number" min="2" max="40" value="10" /></div>
              <div class="field"><label>Target Career Track</label>
                <select class="select" name="target_track">
                  ${state.meta.career_tracks.map((t) => `<option value="${t.id}">${esc(t.title)}</option>`).join("")}
                </select>
              </div>
              <div class="field"><label>Current Level</label>
                <select class="select" name="level">
                  ${state.meta.difficulty_levels.map((l) => `<option value="${l}">${l}</option>`).join("")}
                </select>
              </div>
              <div class="field" style="grid-column:1/-1;"><label>Preferred Learning Style</label>
                <select class="select" name="learning_style">
                  ${state.meta.learning_styles.map((s) => `<option value="${s}">${s}</option>`).join("")}
                </select>
              </div>
            </div>
            <button class="btn btn-primary" type="submit">Create Account &amp; Generate Recommendations</button>
          </form>`;
        $("#regForm").onsubmit = async (e) => {
          e.preventDefault();
          const fd = new FormData(e.target);
          const payload = Object.fromEntries(fd);
          payload.weekly_hours = Number(payload.weekly_hours);
          try {
            const res = await api("/api/auth/register", { method: "POST", body: JSON.stringify(payload) });
            state.users.unshift(res.user);
            state.currentUser = res.user;
            state.chatHistory = [];
            updateSidebarUser();
            closeModal();
            toast(`Account created! Personalized recommendations ready.`);
            navigate("overview");
          } catch (err) { toast(err.message); }
        };
      }
    };

    document.querySelectorAll("[data-atab]").forEach((btn) => {
      btn.onclick = () => {
        document.querySelectorAll("[data-atab]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        renderTab(btn.dataset.atab);
      };
    });
    renderTab("switch");
  }

  function openPreferencesModal() {
    const u = state.currentUser;
    openModal(`
      <div class="modal-head">
        <div>
          <h2 style="margin:0;font-size:18px;">Learning Preferences</h2>
          <p style="margin:2px 0 0;font-size:12.5px;color:#64748b;">Changes immediately re-rank AI recommendations &amp; re-pace your roadmap</p>
        </div>
        <button class="modal-close" id="pClose">×</button>
      </div>
      <form id="prefForm" class="stack" style="gap:12px;">
        <div class="form-grid">
          <div class="field"><label>Career Track</label>
            <select class="select" name="target_track">
              ${state.meta.career_tracks.map((t) => `<option value="${t.id}" ${u.target_track === t.id ? "selected" : ""}>${esc(t.title)}</option>`).join("")}
            </select>
          </div>
          <div class="field"><label>Skill Level</label>
            <select class="select" name="level">
              ${state.meta.difficulty_levels.map((l) => `<option value="${l}" ${u.level === l ? "selected" : ""}>${l}</option>`).join("")}
            </select>
          </div>
          <div class="field"><label>Learning Style</label>
            <select class="select" name="learning_style">
              ${state.meta.learning_styles.map((s) => `<option value="${s}" ${u.learning_style === s ? "selected" : ""}>${s}</option>`).join("")}
            </select>
          </div>
          <div class="field"><label>Weekly Study Hours</label>
            <input class="input" name="weekly_hours" type="number" min="2" max="45" value="${u.weekly_hours}" />
          </div>
        </div>
        <div class="field">
          <label>Domain Interests</label>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:7px;margin-top:4px;">
            ${state.meta.domains.map((d) => `
              <label style="display:flex;align-items:center;gap:7px;font-weight:500;font-size:12.5px;cursor:pointer;">
                <input type="checkbox" name="interests" value="${esc(d)}" ${(u.interests || []).includes(d) ? "checked" : ""} /> ${esc(d)}
              </label>`).join("")}
          </div>
        </div>
        <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:4px;">
          <button type="button" class="btn" id="pCancel">Cancel</button>
          <button type="submit" class="btn btn-primary">Save &amp; Re-Rank</button>
        </div>
      </form>
    `);
    $("#pClose").onclick = closeModal;
    $("#pCancel").onclick = closeModal;
    $("#prefForm").onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const interests = fd.getAll("interests");
      const payload = {
        target_track: fd.get("target_track"),
        level: fd.get("level"),
        learning_style: fd.get("learning_style"),
        weekly_hours: Number(fd.get("weekly_hours")),
        interests: interests.length ? interests : [state.meta.domains[0]],
      };
      const res = await api(`/api/users/${u.id}/profile`, { method: "PUT", body: JSON.stringify(payload) });
      state.currentUser = res.user;
      const idx = state.users.findIndex((x) => x.id === res.user.id);
      if (idx >= 0) state.users[idx] = res.user;
      updateSidebarUser();
      closeModal();
      toast("Preferences saved! AI engine updated.");
      renderCurrentView();
    };
  }

  // ---------- BOOTSTRAP ----------
  async function init() {
    let savedTheme = "aurora";
    try { savedTheme = localStorage.getItem("edupulse_theme") || "aurora"; } catch {}
    applyTheme(savedTheme);
    document.querySelectorAll(".theme-dot").forEach((btn) => {
      btn.addEventListener("click", () => {
        applyTheme(btn.dataset.setTheme);
        toast(`Switched theme: ${btn.title}`);
      });
    });

    document.querySelectorAll(".nav-btn").forEach((b) => b.addEventListener("click", () => navigate(b.dataset.view)));
    $("#menuToggle").onclick = () => $("#sidebar").classList.toggle("open");
    $("#modalBackdrop").addEventListener("click", (e) => { if (e.target.id === "modalBackdrop") closeModal(); });
    $("#userSwitcherBtn").onclick = openUserSwitcherModal;
    $("#editProfileBtn").onclick = openPreferencesModal;
    $("#quickQuizBtn").onclick = () => navigate("quiz");

    try {
      const [meta, usersRes] = await Promise.all([api("/api/meta"), api("/api/users")]);
      state.meta = meta;
      state.weights = { ...meta.default_weights };
      state.users = usersRes.users;
      state.currentUser = usersRes.users.find((u) => u.id === "USR-DEMO-1") || usersRes.users[0];
      updateSidebarUser();
      navigate("overview");
    } catch (err) {
      $("#mainContent").innerHTML = `<div class="card" style="color:#9f1239;background:#fff1f2;">Failed to connect to backend: ${esc(err.message)}</div>`;
    }
  }

  init();
})();
