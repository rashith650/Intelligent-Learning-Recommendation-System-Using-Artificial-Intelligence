/**
 * EduPulse AI — Zero-dependency native SVG Chart Library.
 * Works 100% offline without external CDNs.
 */
window.EduCharts = (() => {
  const esc = (s) =>
    String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  function renderRadial(container, pct, label = "", size = 104, color = "#a5b4fc", track = "rgba(255,255,255,0.2)", textColor = "#fff") {
    const r = (size - 14) / 2;
    const c = 2 * Math.PI * r;
    const clamped = Math.max(0, Math.min(100, Number(pct) || 0));
    const dash = (clamped / 100) * c;
    container.innerHTML = `
      <svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" role="img" aria-label="${esc(label)} ${clamped}%">
        <circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="${track}" stroke-width="9" />
        <circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="${color}" stroke-width="9"
          stroke-linecap="round" stroke-dasharray="${dash.toFixed(1)} ${c.toFixed(1)}"
          transform="rotate(-90 ${size/2} ${size/2})" />
        <text x="${size/2}" y="${size/2 + 2}" text-anchor="middle" dominant-baseline="middle"
          fill="${textColor}" font-size="${size * 0.21}" font-weight="800" font-family="Inter, sans-serif">${Math.round(clamped)}%</text>
        ${label ? `<text x="${size/2}" y="${size/2 + size * 0.20}" text-anchor="middle" fill="${textColor}" opacity="0.8" font-size="9.5" font-weight="600">${esc(label)}</text>` : ""}
      </svg>`;
  }

  function renderRadar(container, items) {
    // items: [{ short, mastery (0..100) }]
    if (!items || !items.length) {
      container.innerHTML = `<div style="color:#64748b;padding:24px;text-align:center;">No skill data yet</div>`;
      return;
    }
    const w = 360, h = 270, cx = w / 2, cy = h / 2 + 4, R = 92;
    const n = items.length;
    const levels = [25, 50, 75, 100];

    const pt = (idx, pct) => {
      const ang = (Math.PI * 2 * idx) / n - Math.PI / 2;
      const rr = (pct / 100) * R;
      return [cx + Math.cos(ang) * rr, cy + Math.sin(ang) * rr];
    };

    const gridPolys = levels.map((lv) => {
      const pts = items.map((_, i) => pt(i, lv).map((v) => v.toFixed(1)).join(",")).join(" ");
      return `<polygon points="${pts}" fill="none" stroke="#e2e8f0" stroke-width="1" />`;
    }).join("");

    const axes = items.map((it, i) => {
      const [x, y] = pt(i, 100);
      const [lx, ly] = pt(i, 122);
      return `
        <line x1="${cx}" y1="${cy}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" stroke="#e2e8f0" stroke-width="1" />
        <text x="${lx.toFixed(1)}" y="${ly.toFixed(1)}" text-anchor="middle" dominant-baseline="middle"
          fill="#334155" font-size="11" font-weight="650">${esc(it.short)}</text>
        <text x="${lx.toFixed(1)}" y="${(ly + 12).toFixed(1)}" text-anchor="middle"
          fill="#4f46e5" font-size="10" font-weight="700">${Math.round(it.mastery)}%</text>`;
    }).join("");

    const dataPts = items.map((it, i) => pt(i, Math.max(8, it.mastery)).map((v) => v.toFixed(1)).join(",")).join(" ");
    const dots = items.map((it, i) => {
      const [x, y] = pt(i, Math.max(8, it.mastery));
      return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="4.2" fill="#4f46e5" stroke="#fff" stroke-width="1.8">
        <title>${esc(it.domain || it.short)}: ${it.mastery}%</title></circle>`;
    }).join("");

    container.innerHTML = `
      <svg viewBox="0 0 ${w} ${h}" style="width:100%;max-height:270px;display:block;">
        ${gridPolys}
        ${axes}
        <polygon points="${dataPts}" fill="rgba(79,70,229,0.18)" stroke="#4f46e5" stroke-width="2.2" />
        ${dots}
      </svg>`;
  }

  function renderBarChart(container, series, color = "#4f46e5", unit = "h") {
    // series: [{ label, hours/value }]
    if (!series || !series.length) return;
    const w = 440, h = 210, padL = 36, padR = 16, padT = 22, padB = 34;
    const maxV = Math.max(1, ...series.map((d) => Number(d.hours ?? d.value) || 0)) * 1.18;
    const innerW = w - padL - padR;
    const innerH = h - padT - padB;
    const step = innerW / series.length;
    const bw = Math.min(36, step * 0.56);

    const grid = [0, 0.5, 1].map((t) => {
      const y = padT + innerH * (1 - t);
      const val = (maxV * t).toFixed(1);
      return `
        <line x1="${padL}" y1="${y.toFixed(1)}" x2="${w - padR}" y2="${y.toFixed(1)}" stroke="#e2e8f0" stroke-dasharray="3 3" />
        <text x="${padL - 7}" y="${(y + 3).toFixed(1)}" text-anchor="end" fill="#64748b" font-size="10">${val}</text>`;
    }).join("");

    const bars = series.map((d, i) => {
      const v = Number(d.hours ?? d.value) || 0;
      const bh = (v / maxV) * innerH;
      const x = padL + step * i + (step - bw) / 2;
      const y = padT + innerH - bh;
      return `
        <g>
          <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${bw.toFixed(1)}" height="${Math.max(2, bh).toFixed(1)}"
            rx="6" fill="${color}" opacity="0.9">
            <title>${esc(d.label)}: ${v}${unit}</title>
          </rect>
          <text x="${(x + bw / 2).toFixed(1)}" y="${(y - 6).toFixed(1)}" text-anchor="middle" fill="#334155" font-size="10" font-weight="700">${v.toFixed(1)}${unit}</text>
          <text x="${(x + bw / 2).toFixed(1)}" y="${h - 12}" text-anchor="middle" fill="#64748b" font-size="11" font-weight="600">${esc(d.label)}</text>
        </g>`;
    }).join("");

    container.innerHTML = `<svg viewBox="0 0 ${w} ${h}" style="width:100%;max-height:220px;display:block;">${grid}${bars}</svg>`;
  }

  function renderGroupedModelsChart(container, models) {
    // Compare Precision@K, Recall@K, NDCG@K, Hit Rate@K across models
    const metrics = [
      { key: "precision_at_k", label: "P@K", color: "#4f46e5" },
      { key: "recall_at_k", label: "R@K", color: "#0284c7" },
      { key: "ndcg_at_k", label: "NDCG@K", color: "#059669" },
      { key: "hit_rate_at_k", label: "Hit@K", color: "#7c3aed" },
    ];
    const w = 680, h = 270, padL = 42, padR = 16, padT = 34, padB = 44;
    const innerW = w - padL - padR;
    const innerH = h - padT - padB;
    const maxV = Math.max(40, ...models.flatMap((m) => metrics.map((mk) => m[mk.key]))) * 1.12;
    const groupW = innerW / models.length;
    const bw = Math.min(22, (groupW - 22) / metrics.length);

    const legend = metrics.map((mk, idx) => `
      <g transform="translate(${padL + idx * 96}, 12)">
        <rect width="10" height="10" rx="2" fill="${mk.color}" />
        <text x="15" y="9" fill="#334155" font-size="11" font-weight="650">${mk.label}</text>
      </g>`).join("");

    const grid = [0, 0.25, 0.5, 0.75, 1].map((t) => {
      const y = padT + innerH * (1 - t);
      return `
        <line x1="${padL}" y1="${y.toFixed(1)}" x2="${w - padR}" y2="${y.toFixed(1)}" stroke="#e2e8f0" stroke-dasharray="3 3" />
        <text x="${padL - 8}" y="${(y + 3).toFixed(1)}" text-anchor="end" fill="#64748b" font-size="10">${Math.round(maxV * t)}%</text>`;
    }).join("");

    const groups = models.map((m, gi) => {
      const gx = padL + gi * groupW + (groupW - bw * metrics.length - 9) / 2;
      const shortName = m.model.replace(" (TF-IDF)", "").replace(" (KNN)", "").replace(" Baseline", "");
      const bars = metrics.map((mk, mi) => {
        const v = Number(m[mk.key]) || 0;
        const bh = (v / maxV) * innerH;
        const x = gx + mi * (bw + 3);
        const y = padT + innerH - bh;
        return `
          <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${bw.toFixed(1)}" height="${Math.max(2, bh).toFixed(1)}"
            rx="4" fill="${mk.color}">
            <title>${esc(m.model)} — ${mk.label}: ${v}%</title>
          </rect>`;
      }).join("");
      return `
        <g>
          ${bars}
          <text x="${(padL + gi * groupW + groupW / 2).toFixed(1)}" y="${h - 14}" text-anchor="middle"
            fill="${m.model.includes("Hybrid") ? "#312e81" : "#475569"}" font-size="11.5" font-weight="${m.model.includes("Hybrid") ? "800" : "600"}">${esc(shortName)}</text>
        </g>`;
    }).join("");

    container.innerHTML = `<svg viewBox="0 0 ${w} ${h}" style="width:100%;max-height:280px;display:block;">${legend}${grid}${groups}</svg>`;
  }

  function renderClusterScatter(container, data, activeUserId) {
    const palette = ["#4f46e5", "#059669", "#0284c7", "#d97706", "#e11d48", "#7c3aed"];
    const pts = data.points || [];
    if (!pts.length) return;

    const w = 520, h = 290, padL = 42, padR = 20, padT = 20, padB = 38;
    const xs = pts.map((p) => p.x), ys = pts.map((p) => p.y);
    const minX = Math.min(...xs) - 0.12, maxX = Math.max(...xs) + 0.12;
    const minY = Math.min(...ys) - 0.12, maxY = Math.max(...ys) + 0.12;
    const sx = (x) => padL + ((x - minX) / Math.max(0.01, maxX - minX)) * (w - padL - padR);
    const sy = (y) => padT + (1 - (y - minY) / Math.max(0.01, maxY - minY)) * (h - padT - padB);

    const grid = `
      <rect x="${padL}" y="${padT}" width="${w - padL - padR}" height="${h - padT - padB}" rx="8" fill="#f8fafc" stroke="#e2e8f0" />
      <line x1="${padL}" y1="${sy(0).toFixed(1)}" x2="${w - padR}" y2="${sy(0).toFixed(1)}" stroke="#e2e8f0" stroke-dasharray="4 4" />
      <line x1="${sx(0).toFixed(1)}" y1="${padT}" x2="${sx(0).toFixed(1)}" y2="${h - padB}" stroke="#e2e8f0" stroke-dasharray="4 4" />
      <text x="${(w + padL - padR) / 2}" y="${h - 10}" text-anchor="middle" fill="#64748b" font-size="11" font-weight="600">PCA Component 1</text>
      <text x="14" y="${h / 2}" text-anchor="middle" fill="#64748b" font-size="11" font-weight="600" transform="rotate(-90 14 ${h / 2})">PCA Component 2</text>`;

    const dots = pts.map((p) => {
      const col = palette[p.cluster % palette.length];
      const isMe = p.id === activeUserId;
      const r = isMe ? 8.5 : (p.role === "student" ? 6.5 : 5);
      return `
        <g>
          <circle cx="${sx(p.x).toFixed(1)}" cy="${sy(p.y).toFixed(1)}" r="${r}"
            fill="${col}" fill-opacity="${isMe ? 1 : 0.78}"
            stroke="${isMe ? "#0f172a" : "#fff"}" stroke-width="${isMe ? 2.5 : 1.4}">
            <title>${esc(p.name)} (${esc(p.cluster_name)}) · ${esc(p.level)} · ${p.interactions} interactions</title>
          </circle>
          ${isMe ? `<text x="${sx(p.x).toFixed(1)}" y="${(sy(p.y) - 12).toFixed(1)}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#0f172a">You</text>` : ""}
        </g>`;
    }).join("");

    const legendHtml = (data.summary || []).map((s) => `
      <span style="display:inline-flex;align-items:center;gap:5px;font-size:11.5px;color:#334155;margin-right:12px;">
        <span style="width:9px;height:9px;border-radius:50%;background:${palette[s.cluster % palette.length]};display:inline-block;"></span>
        ${esc(s.label)} <b>(${s.count})</b>
      </span>`).join("");

    container.innerHTML = `
      <svg viewBox="0 0 ${w} ${h}" style="width:100%;max-height:290px;display:block;">${grid}${dots}</svg>
      <div style="margin-top:8px;display:flex;flex-wrap:wrap;gap:4px;">${legendHtml}</div>`;
  }

  function renderHeatmap(container, data) {
    const labels = data.labels || [];
    const mat = data.matrix || [];
    const n = labels.length;
    if (!n) return;

    const cell = 52, padL = 72, padT = 36;
    const w = padL + n * cell + 16;
    const h = padT + n * cell + 14;

    let cells = "";
    for (let i = 0; i < n; i++) {
      cells += `<text x="${padL - 8}" y="${padT + i * cell + cell / 2 + 4}" text-anchor="end" fill="#334155" font-size="10.5" font-weight="650">${esc(labels[i])}</text>`;
      cells += `<text x="${padL + i * cell + cell / 2}" y="${padT - 10}" text-anchor="middle" fill="#334155" font-size="10" font-weight="650">${esc(labels[i])}</text>`;
      for (let j = 0; j < n; j++) {
        const v = mat[i][j];
        const alpha = 0.08 + v * 0.86;
        const txtCol = v > 0.55 ? "#fff" : "#1e1b4b";
        cells += `
          <rect x="${padL + j * cell + 2}" y="${padT + i * cell + 2}" width="${cell - 4}" height="${cell - 4}"
            rx="6" fill="rgba(79,70,229,${alpha.toFixed(2)})">
            <title>${esc(labels[i])} ↔ ${esc(labels[j])}: Cosine ${v.toFixed(2)}</title>
          </rect>
          <text x="${padL + j * cell + cell / 2}" y="${padT + i * cell + cell / 2 + 4}" text-anchor="middle"
            fill="${txtCol}" font-size="11" font-weight="700" font-family="Consolas, monospace">${v.toFixed(2)}</text>`;
      }
    }
    container.innerHTML = `<svg viewBox="0 0 ${w} ${h}" style="width:100%;max-height:330px;display:block;">${cells}</svg>`;
  }

  return { renderRadial, renderRadar, renderBarChart, renderGroupedModelsChart, renderClusterScatter, renderHeatmap };
})();
