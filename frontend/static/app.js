/**
 * SPK Pemilihan Provider Internet Rumah (Topik 12 — AHP + SAW)
 * Subsistem Antarmuka Pengguna — Vanilla ES6+ + Chart.js Lokal (100% Offline-Safe)
 */

const STATE = {
  activeTab: 'dashboard',
  presentationMode: false,
  sawData: null,
  ahpPreview: null,
  scenariosAll: null,
  lastSensitivity: null,
  confirmResolve: null,
  charts: {
    top10: null,
    radar: null,
    ahpWeights: null,
    sensitivity: null,
  },
};

const TAB_TITLES = {
  dashboard: 'Dashboard & Rekomendasi ISP',
  data: 'Data Alternatif Paket ISP',
  ahp: 'Kriteria & Pembobotan AHP',
  audit: 'Audit Perhitungan Manual (AHP + SAW)',
  analysis: 'Simulasi Decision Analysis',
};

const CRITERIA_META = [
  { code: 'C1', field: 'c1_harga_bulanan', short: 'Harga Bulanan', cat: 'Cost' },
  { code: 'C2', field: 'c2_area', short: 'Area Didukung', cat: 'Benefit' },
  { code: 'C3', field: 'c3_kecepatan', short: 'Kecepatan', cat: 'Benefit' },
  { code: 'C4', field: 'c4_tv_kabel', short: 'TV Kabel', cat: 'Benefit' },
  { code: 'C5', field: 'c5_biaya_registrasi', short: 'Biaya Registrasi', cat: 'Cost' },
];

// Lightweight Chart.js inline plugin for crisp direct value labels (projector-friendly)
const barValueLabelsPlugin = {
  id: 'barValueLabels',
  afterDatasetsDraw(chart, _args, opts) {
    if (!opts || !opts.enabled) return;
    const { ctx } = chart;
    const isHorizontal = chart.options.indexAxis === 'y';
    const fontSize = STATE.presentationMode ? 12.5 : 11;
    ctx.save();
    ctx.font = `700 ${fontSize}px ui-monospace, SFMono-Regular, Menlo, monospace`;
    ctx.fillStyle = '#0f172a';
    chart.data.datasets.forEach((ds, dsIdx) => {
      const meta = chart.getDatasetMeta(dsIdx);
      if (meta.hidden) return;
      meta.data.forEach((bar, i) => {
        const val = ds.data[i];
        if (val == null) return;
        const txt = opts.formatter ? opts.formatter(val) : String(val);
        if (isHorizontal) {
          ctx.textAlign = 'left';
          ctx.textBaseline = 'middle';
          ctx.fillText(txt, bar.x + 6, bar.y);
        } else {
          ctx.textAlign = 'center';
          ctx.textBaseline = 'bottom';
          ctx.fillText(txt, bar.x, bar.y - 5);
        }
      });
    });
    ctx.restore();
  },
};

// --------------------------- UTILITIES ---------------------------
function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function fmtRp(val) {
  return 'Rp ' + Math.round(Number(val)).toLocaleString('id-ID');
}

function fmtNum(val, digits = 4) {
  return Number(val).toFixed(digits);
}

function chartFontSize(base = 11.5) {
  return STATE.presentationMode ? base + 2 : base;
}

function showToast(message, type = 'success') {
  const container = document.getElementById('toastContainer');
  const el = document.createElement('div');
  el.className = `toast toast-${type}`;
  el.innerHTML = `<span>${escapeHtml(message)}</span><button type="button" style="background:none;border:0;color:inherit;font-size:16px;font-weight:700;cursor:pointer;" aria-label="Tutup notifikasi">&times;</button>`;
  el.querySelector('button').addEventListener('click', () => el.remove());
  container.appendChild(el);
  setTimeout(() => { if (el.parentNode) el.remove(); }, 4500);
}

function openConfirmDialog(title, message, acceptLabel = 'Lanjutkan') {
  return new Promise((resolve) => {
    STATE.confirmResolve = resolve;
    document.getElementById('confirmModalTitle').textContent = title;
    document.getElementById('confirmModalMessage').textContent = message;
    document.getElementById('btnAcceptConfirm').textContent = acceptLabel;
    document.getElementById('confirmModal').classList.remove('hidden');
    document.getElementById('btnAcceptConfirm').focus();
  });
}

function closeConfirmDialog(accepted) {
  document.getElementById('confirmModal').classList.add('hidden');
  if (STATE.confirmResolve) {
    const fn = STATE.confirmResolve;
    STATE.confirmResolve = null;
    fn(accepted);
  }
}

async function apiFetch(url, options = {}) {
  const resp = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  const contentType = resp.headers.get('content-type') || '';
  const data = contentType.includes('application/json') ? await resp.json() : await resp.text();
  if (!resp.ok) {
    const msg = (data && (data.detail || data.message)) || `HTTP Error ${resp.status}`;
    const err = new Error(msg);
    err.data = data;
    err.status = resp.status;
    throw err;
  }
  return data;
}

// --------------------------- NAVIGATION & PRESENTATION MODE ---------------------------
function switchTab(tabName) {
  STATE.activeTab = tabName;
  document.body.classList.remove('mobile-nav-open');
  document.getElementById('topbarPageTitle').textContent = TAB_TITLES[tabName] || 'SPK Provider ISP';

  document.querySelectorAll('.tab-btn').forEach(btn => {
    const isActive = btn.dataset.tab === tabName;
    btn.classList.toggle('active', isActive);
    btn.setAttribute('aria-selected', String(isActive));
  });
  document.querySelectorAll('.tab-panel').forEach(panel => {
    panel.classList.toggle('hidden', panel.id !== `panel-${tabName}`);
  });

  rerenderVisibleCharts();
}

function rerenderVisibleCharts() {
  if (STATE.activeTab === 'dashboard' && STATE.sawData) {
    renderTop10Chart();
    renderRadarChart();
  } else if (STATE.activeTab === 'ahp' && STATE.ahpPreview) {
    renderAhpWeightsChart(STATE.ahpPreview);
  } else if (STATE.activeTab === 'analysis') {
    if (!STATE.scenariosAll) loadAllScenarios();
    if (STATE.lastSensitivity) renderSensitivityChart(STATE.lastSensitivity);
  }
}

function togglePresentationMode(forceState) {
  const next = typeof forceState === 'boolean' ? forceState : !STATE.presentationMode;
  STATE.presentationMode = next;
  document.body.classList.toggle('presentation-mode', next);
  if (next) {
    document.body.classList.add('sidebar-collapsed');
  } else {
    document.body.classList.remove('sidebar-collapsed');
  }
  const btn = document.getElementById('btnPresentationMode');
  btn.classList.toggle('active', next);
  btn.setAttribute('aria-pressed', String(next));
  document.getElementById('btnPresentationLabel').textContent = next ? 'Presentasi: ON' : 'Mode Presentasi';
  document.getElementById('presentationBanner').classList.toggle('hidden', !next);
  rerenderVisibleCharts();
}

// --------------------------- CORE DATA LOAD ---------------------------
async function loadAllData() {
  try {
    const data = await apiFetch('/api/saw');
    STATE.sawData = data;
    STATE.ahpPreview = data.ahp;

    updateHeaderAndWarning(data);
    populateProviderFilters(data.providers);
    renderDashboard();
    renderAlternativesTable();
    renderAhpTab(data.ahp);
    renderAuditTab();
    populateAnalysisSelectors();
    await loadAllScenarios();
  } catch (err) {
    showToast(`Gagal memuat data sistem: ${err.message}`, 'error');
  }
}

function updateHeaderAndWarning(data) {
  const total = data.total_alternatives;
  const cr = data.ahp.cr;
  const ok = data.ahp.is_consistent;
  const top1 = data.saw.summary.top_alternative;

  document.getElementById('headerAltBadge').innerHTML =
    `<span class="dot ${total >= 45 ? 'dot-ok' : 'dot-warn'}"></span><span>${total} Paket ISP</span>`;

  document.getElementById('headerCrBadge').innerHTML =
    `<span class="dot ${ok ? 'dot-ok' : 'dot-err'}"></span><span>CR ${fmtNum(cr, 4)} · ${escapeHtml(data.ahp.status)}</span>`;

  document.getElementById('headerTop1Badge').innerHTML =
    `<span class="dot dot-brand"></span><span>#1 ${escapeHtml(top1.kode)} (${fmtNum(top1.preference_score, 4)})</span>`;

  const banner = document.getElementById('globalWarningBanner');
  if (data.warning_below_min) {
    document.getElementById('globalWarningText').textContent = data.warning_below_min;
    banner.classList.remove('hidden');
  } else {
    banner.classList.add('hidden');
  }
}

function populateProviderFilters(providers) {
  ['dashProviderFilter', 'dataProviderFilter'].forEach(id => {
    const sel = document.getElementById(id);
    const prev = sel.value || 'all';
    sel.innerHTML = `<option value="all">Semua Provider (${providers.length})</option>`;
    providers.forEach(p => {
      const opt = document.createElement('option');
      opt.value = p;
      opt.textContent = p;
      sel.appendChild(opt);
    });
    sel.value = [...sel.options].some(o => o.value === prev) ? prev : 'all';
  });
}

// --------------------------- TAB 1: DASHBOARD ---------------------------
function renderDashboard() {
  const { ahp, saw, providers, total_alternatives } = STATE.sawData;
  const top1 = saw.summary.top_alternative;
  const top2 = saw.summary.runner_up;

  document.getElementById('kpiTotalAlt').textContent = `${total_alternatives} Paket`;
  document.getElementById('kpiProvidersInfo').textContent = `${providers.length} provider internet rumah (min. 45)`;

  const kpiCr = document.getElementById('kpiCrVal');
  kpiCr.textContent = fmtNum(ahp.cr, 4);
  kpiCr.style.color = ahp.is_consistent ? 'var(--ok-text)' : 'var(--err-text)';
  document.getElementById('kpiCrStatus').textContent = `${ahp.status} (batas CR <= 0,10)`;

  document.getElementById('kpiTop1Name').textContent = `${top1.kode} · ${top1.nama_alternatif}`;
  document.getElementById('kpiTop1Score').textContent = `Skor Preferensi Vi: ${fmtNum(top1.preference_score, 4)}`;

  document.getElementById('kpiGapTop2').textContent = fmtNum(saw.summary.score_gap_top2, 4);
  document.getElementById('kpiRunnerUpName').textContent = top2
    ? `Runner-Up: ${top2.kode} · ${top2.nama_alternatif} (${fmtNum(top2.preference_score, 4)})`
    : '-';

  const podiumMeta = [
    { cls: 'rank-1', badgeCls: 'badge-brand', label: 'PERINGKAT #1 · TERBAIK' },
    { cls: '', badgeCls: 'badge-neutral', label: 'PERINGKAT #2 · RUNNER-UP' },
    { cls: '', badgeCls: 'badge-warn', label: 'PERINGKAT #3' },
  ];
  document.getElementById('podiumGrid').innerHTML = saw.rankings.slice(0, 3).map((item, idx) => {
    const pm = podiumMeta[idx];
    return `
      <article class="podium-card ${pm.cls}">
        <div>
          <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;">
            <span class="badge ${pm.badgeCls}">${pm.label}</span>
            <span class="mono" style="font-size:12px;font-weight:700;color:var(--ink-secondary);">${escapeHtml(item.kode)}</span>
          </div>
          <h3 style="margin:0;font-size:16px;font-weight:800;letter-spacing:-0.02em;color:var(--ink-primary);">${escapeHtml(item.nama_alternatif)}</h3>
          <div style="font-size:12.5px;font-weight:600;color:var(--brand-primary);margin-top:2px;">${escapeHtml(item.provider)}</div>
        </div>
        <div class="podium-specs">
          <div><span class="spec-label">C1 Harga/Bln</span><span class="spec-val mono">${fmtRp(item.c1_harga_bulanan)}</span></div>
          <div><span class="spec-label">C3 Kecepatan</span><span class="spec-val mono">${item.c3_kecepatan} Mbps</span></div>
          <div><span class="spec-label">C2 Area</span><span class="spec-val mono">${item.c2_area} / 100</span></div>
          <div><span class="spec-label">C4 TV Kabel</span><span class="spec-val mono">${item.c4_tv_kabel} / 100</span></div>
          <div style="grid-column:span 2;"><span class="spec-label">C5 Biaya Registrasi</span><span class="spec-val mono">${fmtRp(item.c5_biaya_registrasi)}</span></div>
        </div>
        <div style="display:flex;align-items:baseline;justify-content:space-between;padding-top:10px;border-top:1px solid var(--border-color);">
          <span style="font-size:12px;font-weight:600;color:var(--ink-secondary);">Skor Preferensi (V<sub>i</sub>)</span>
          <span class="mono" style="font-size:22px;font-weight:800;color:var(--brand-primary);">${fmtNum(item.preference_score, 4)}</span>
        </div>
      </article>
    `;
  }).join('');

  const selA = document.getElementById('radarSelectA');
  const selB = document.getElementById('radarSelectB');
  const optsHtml = saw.rankings.map(r =>
    `<option value="${escapeHtml(r.kode)}">#${r.rank} ${escapeHtml(r.kode)} — ${escapeHtml(r.nama_alternatif)}</option>`
  ).join('');
  selA.innerHTML = optsHtml;
  selB.innerHTML = optsHtml;
  if (saw.rankings.length >= 2) {
    selA.value = saw.rankings[0].kode;
    selB.value = saw.rankings[1].kode;
  }

  renderTop10Chart();
  renderRadarChart();
  renderDashboardRankingTable();
}

function renderTop10Chart() {
  const top10 = STATE.sawData.saw.rankings.slice(0, 10);
  const ctx = document.getElementById('chartTop10').getContext('2d');
  if (STATE.charts.top10) STATE.charts.top10.destroy();

  const maxScore = top10[0]?.preference_score || 0.8;
  const xMax = Math.min(1.0, Math.ceil((maxScore + 0.1) * 10) / 10);

  STATE.charts.top10 = new Chart(ctx, {
    type: 'bar',
    plugins: [barValueLabelsPlugin],
    data: {
      labels: top10.map(r => `#${r.rank} ${r.kode} · ${r.nama_alternatif}`),
      datasets: [{
        label: 'Skor Preferensi SAW (Vi)',
        data: top10.map(r => Number(r.preference_score.toFixed(4))),
        backgroundColor: top10.map((_, i) =>
          i === 0 ? '#1e40af' : i === 1 ? '#0284c7' : i === 2 ? '#059669' : '#94a3b8'
        ),
        borderRadius: 6,
        barThickness: STATE.presentationMode ? 24 : 20,
      }],
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      layout: { padding: { right: 64 } },
      plugins: {
        legend: { display: false },
        barValueLabels: { enabled: true, formatter: v => Number(v).toFixed(4) },
        tooltip: {
          callbacks: {
            label: c => ` Skor Vi: ${Number(c.raw).toFixed(4)}`,
          },
        },
      },
      scales: {
        x: {
          min: 0,
          max: xMax,
          grid: { color: '#f1f5f9' },
          ticks: { font: { size: chartFontSize(11) }, color: '#475569' },
        },
        y: {
          grid: { display: false },
          ticks: { font: { size: chartFontSize(11.5), weight: '600' }, color: '#0f172a' },
        },
      },
    },
  });
}

function renderRadarChart() {
  const rankings = STATE.sawData.saw.rankings;
  const kodeA = document.getElementById('radarSelectA').value || rankings[0]?.kode;
  const kodeB = document.getElementById('radarSelectB').value || rankings[1]?.kode;
  const altA = rankings.find(r => r.kode === kodeA) || rankings[0];
  const altB = rankings.find(r => r.kode === kodeB) || rankings[1] || rankings[0];
  if (!altA || !altB) return;

  const ctx = document.getElementById('chartRadar').getContext('2d');
  if (STATE.charts.radar) STATE.charts.radar.destroy();

  const labels = ['C1 Harga (Cost)', 'C2 Area', 'C3 Kecepatan', 'C4 TV Kabel', 'C5 Registrasi (Cost)'];
  const valsA = ['C1', 'C2', 'C3', 'C4', 'C5'].map(c => Number(altA.normalized_values[c].toFixed(4)));
  const valsB = ['C1', 'C2', 'C3', 'C4', 'C5'].map(c => Number(altB.normalized_values[c].toFixed(4)));

  STATE.charts.radar = new Chart(ctx, {
    type: 'radar',
    data: {
      labels,
      datasets: [
        {
          label: `#${altA.rank} ${altA.kode} (${altA.provider})`,
          data: valsA,
          borderColor: '#1e40af',
          backgroundColor: 'rgba(30, 64, 175, 0.16)',
          pointBackgroundColor: '#1e40af',
          pointStyle: 'circle',
          pointRadius: 4,
          borderWidth: 2.5,
        },
        {
          label: `#${altB.rank} ${altB.kode} (${altB.provider})`,
          data: valsB,
          borderColor: '#059669',
          backgroundColor: 'rgba(5, 150, 105, 0.14)',
          pointBackgroundColor: '#059669',
          pointStyle: 'rectRot',
          pointRadius: 5,
          borderDash: [6, 4],
          borderWidth: 2.5,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        r: {
          min: 0,
          max: 1,
          ticks: { stepSize: 0.25, font: { size: chartFontSize(10) }, backdropColor: 'transparent', color: '#475569' },
          pointLabels: { font: { size: chartFontSize(11), weight: '600' }, color: '#0f172a' },
        },
      },
      plugins: {
        legend: {
          position: 'bottom',
          labels: { usePointStyle: true, font: { size: chartFontSize(11.5), weight: '600' }, color: '#0f172a' },
        },
      },
    },
  });
}

function renderDashboardRankingTable() {
  const q = document.getElementById('dashSearch').value.trim().toLowerCase();
  const prov = document.getElementById('dashProviderFilter').value;
  const rows = STATE.sawData.saw.rankings.filter(r => {
    const matchProv = prov === 'all' || r.provider === prov;
    const matchQ = !q || r.kode.toLowerCase().includes(q) || r.nama_alternatif.toLowerCase().includes(q) || r.provider.toLowerCase().includes(q);
    return matchProv && matchQ;
  });

  document.getElementById('dashTableCount').textContent =
    `Menampilkan ${rows.length} dari ${STATE.sawData.saw.rankings.length} alternatif paket ISP`;

  document.getElementById('dashRankingBody').innerHTML = rows.map(r => {
    const badgeCls = r.rank === 1 ? 'badge-brand' : r.rank === 2 ? 'badge-neutral' : r.rank === 3 ? 'badge-warn' : '';
    const rankCell = badgeCls
      ? `<span class="badge ${badgeCls} mono">#${r.rank}</span>`
      : `<span class="mono" style="font-weight:600;color:var(--ink-secondary);">#${r.rank}</span>`;
    return `
      <tr>
        <td class="text-center">${rankCell}</td>
        <td class="mono" style="font-weight:700;">${escapeHtml(r.kode)}</td>
        <td style="font-weight:600;">${escapeHtml(r.nama_alternatif)}</td>
        <td><span class="badge badge-neutral">${escapeHtml(r.provider)}</span></td>
        <td class="text-right mono">${fmtRp(r.c1_harga_bulanan)}</td>
        <td class="text-right mono">${r.c2_area}</td>
        <td class="text-right mono">${r.c3_kecepatan} Mbps</td>
        <td class="text-right mono">${r.c4_tv_kabel}</td>
        <td class="text-right mono">${fmtRp(r.c5_biaya_registrasi)}</td>
        <td class="text-right mono" style="font-weight:800;color:var(--brand-primary);">${fmtNum(r.preference_score, 4)}</td>
      </tr>
    `;
  }).join('');
}

// --------------------------- TAB 2: DATA ALTERNATIF ---------------------------
function renderAlternativesTable() {
  const q = document.getElementById('dataSearch').value.trim().toLowerCase();
  const prov = document.getElementById('dataProviderFilter').value;
  const rows = STATE.sawData.saw.decision_rows.filter(r => {
    const matchProv = prov === 'all' || r.provider === prov;
    const matchQ = !q || r.kode.toLowerCase().includes(q) || r.nama_alternatif.toLowerCase().includes(q) || r.provider.toLowerCase().includes(q);
    return matchProv && matchQ;
  });

  document.getElementById('dataCountLabel').textContent =
    `Menampilkan ${rows.length} dari ${STATE.sawData.total_alternatives} data alternatif`;

  const tbody = document.getElementById('dataAlternativesBody');
  tbody.innerHTML = rows.map(r => `
    <tr>
      <td class="mono" style="font-weight:700;">${escapeHtml(r.kode)}</td>
      <td style="font-weight:600;">${escapeHtml(r.nama_alternatif)}</td>
      <td><span class="badge badge-brand">${escapeHtml(r.provider)}</span></td>
      <td class="text-right mono">${fmtRp(r.c1_harga_bulanan)}</td>
      <td class="text-right mono">${r.c2_area}</td>
      <td class="text-right mono">${r.c3_kecepatan} Mbps</td>
      <td class="text-right mono">${r.c4_tv_kabel}</td>
      <td class="text-right mono">${fmtRp(r.c5_biaya_registrasi)}</td>
      <td class="text-center" style="white-space:nowrap;">
        <button data-edit="${escapeHtml(r.kode)}" type="button" class="btn btn-secondary btn-sm">Edit</button>
        <button data-delete="${escapeHtml(r.kode)}" type="button" class="btn btn-danger-soft btn-sm admin-only" style="margin-left:4px;">Hapus</button>
      </td>
    </tr>
  `).join('');

  tbody.querySelectorAll('[data-edit]').forEach(btn => {
    btn.addEventListener('click', () => openEditModal(btn.dataset.edit));
  });
  tbody.querySelectorAll('[data-delete]').forEach(btn => {
    btn.addEventListener('click', () => handleDeleteAlternative(btn.dataset.delete));
  });
}

function openCreateModal() {
  document.getElementById('altFormMode').value = 'create';
  document.getElementById('altModalTitle').textContent = 'Tambah Alternatif Paket ISP';
  const kodeInput = document.getElementById('formKode');
  kodeInput.disabled = false;
  document.getElementById('altForm').reset();
  const existing = STATE.sawData?.saw.decision_rows.map(r => r.kode) || [];
  let nextNum = existing.length + 1;
  while (existing.includes('A' + String(nextNum).padStart(2, '0'))) nextNum++;
  kodeInput.value = 'A' + String(nextNum).padStart(2, '0');
  document.getElementById('altModal').classList.remove('hidden');
  document.getElementById('formProvider').focus();
}

function openEditModal(kode) {
  const item = STATE.sawData.saw.decision_rows.find(r => r.kode === kode);
  if (!item) return;
  document.getElementById('altFormMode').value = 'edit';
  document.getElementById('altModalTitle').textContent = `Edit Alternatif — ${item.kode}`;
  const kodeInput = document.getElementById('formKode');
  kodeInput.value = item.kode;
  kodeInput.disabled = true;
  document.getElementById('formProvider').value = item.provider;
  document.getElementById('formNama').value = item.nama_alternatif;
  document.getElementById('formC1').value = item.c1_harga_bulanan;
  document.getElementById('formC2').value = item.c2_area;
  document.getElementById('formC3').value = item.c3_kecepatan;
  document.getElementById('formC4').value = item.c4_tv_kabel;
  document.getElementById('formC5').value = item.c5_biaya_registrasi;
  document.getElementById('altModal').classList.remove('hidden');
}

function closeAltModal() {
  document.getElementById('altModal').classList.add('hidden');
}

async function handleAltFormSubmit(e) {
  e.preventDefault();
  const mode = document.getElementById('altFormMode').value;
  const kode = document.getElementById('formKode').value.trim().toUpperCase();
  const payload = {
    kode,
    provider: document.getElementById('formProvider').value.trim(),
    nama_alternatif: document.getElementById('formNama').value.trim(),
    c1_harga_bulanan: Number(document.getElementById('formC1').value),
    c2_area: Number(document.getElementById('formC2').value),
    c3_kecepatan: Number(document.getElementById('formC3').value),
    c4_tv_kabel: Number(document.getElementById('formC4').value),
    c5_biaya_registrasi: Number(document.getElementById('formC5').value),
  };

  try {
    if (mode === 'create') {
      const res = await apiFetch('/api/alternatives', { method: 'POST', body: JSON.stringify(payload) });
      showToast(res.message, 'success');
    } else {
      const { kode: _ignored, ...updateBody } = payload;
      const res = await apiFetch(`/api/alternatives/${encodeURIComponent(kode)}`, { method: 'PUT', body: JSON.stringify(updateBody) });
      showToast(res.message, 'success');
    }
    closeAltModal();
    await loadAllData();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function handleDeleteAlternative(kode) {
  const ok = await openConfirmDialog(
    `Hapus Alternatif ${kode}?`,
    `Data paket ${kode} akan dihapus dari database SQLite. Anda selalu bisa mengembalikannya melalui tombol Reset 50 Data Default.`,
    'Hapus Data'
  );
  if (!ok) return;
  try {
    const res = await apiFetch(`/api/alternatives/${encodeURIComponent(kode)}`, { method: 'DELETE' });
    showToast(res.message, res.warning_below_min ? 'warning' : 'success');
    await loadAllData();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function handleResetAlternatives() {
  const ok = await openConfirmDialog(
    'Reset 50 Data Default?',
    'Seluruh data alternatif di database SQLite akan dikembalikan ke 50 paket default dari data/isp_alternatives.csv.',
    'Reset Data'
  );
  if (!ok) return;
  try {
    const res = await apiFetch('/api/alternatives/reset', { method: 'POST' });
    showToast(res.message, 'success');
    await loadAllData();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function handleImportCsvFile(event) {
  const file = event.target.files?.[0];
  if (!file) return;
  try {
    const text = await file.text();
    const res = await apiFetch('/api/alternatives/import/csv', {
      method: 'POST',
      body: JSON.stringify({ csv_content: text }),
    });
    showToast(res.message, res.warning_below_min ? 'warning' : 'success');
    await loadAllData();
  } catch (err) {
    showToast(`Import CSV gagal: ${err.message}`, 'error');
  } finally {
    event.target.value = '';
  }
}

// --------------------------- TAB 3: AHP ---------------------------
function renderAhpCriteriaTable(ahp) {
  const critBody = document.getElementById('ahpCriteriaTableBody');
  critBody.innerHTML = ahp.criteria_details.map(c => `
    <tr>
      <td class="mono" style="font-weight:800;color:var(--brand-primary);">${escapeHtml(c.code)}</td>
      <td style="font-weight:600;">${escapeHtml(c.name)}</td>
      <td class="text-center">
        <span class="badge ${c.category === 'Cost' ? 'badge-err' : 'badge-ok'}">${escapeHtml(c.category)}</span>
      </td>
      <td style="color:var(--ink-secondary);">${escapeHtml(c.unit)}</td>
      <td class="text-right mono" style="font-weight:800;">${fmtNum(c.weight, 5)}</td>
      <td class="text-right mono" style="font-weight:700;color:var(--brand-primary);">${c.weight_percent.toFixed(2)}%</td>
    </tr>
  `).join('') + `
    <tr style="background:var(--bg-subtle);font-weight:800;">
      <td colspan="4" class="text-right">Total Bobot Prioritas (&Sigma;w<sub>j</sub>)</td>
      <td class="text-right mono">${fmtNum(ahp.weight_sum, 5)}</td>
      <td class="text-right mono" style="color:var(--brand-primary);">100.00%</td>
    </tr>
  `;
}

function renderAhpTab(ahp) {
  STATE.ahpPreview = ahp;
  renderAhpCriteriaTable(ahp);

  const matBody = document.getElementById('ahpMatrixBody');
  const mat = ahp.pairwise_matrix;
  matBody.innerHTML = CRITERIA_META.map((crit, i) => {
    const cells = CRITERIA_META.map((_, j) => {
      const val = mat[i][j];
      if (i === j) {
        return `<td class="mono" style="background:var(--bg-subtle);font-weight:700;color:var(--ink-secondary);">1.00000</td>`;
      }
      if (i < j) {
        return `
          <td class="ahp-cell-upper">
            <input
              data-ahp-i="${i}" data-ahp-j="${j}"
              type="number" step="0.00001" min="0.11111" max="9"
              value="${Number(val.toFixed(5))}"
              aria-label="Perbandingan ${crit.code} dibanding ${CRITERIA_META[j].code}"
              class="ahp-cell-input"
            />
          </td>
        `;
      }
      return `<td id="ahp-recip-${i}-${j}" class="mono" style="background:#f8fafc;color:var(--ink-secondary);">${val.toFixed(5)}</td>`;
    }).join('');
    return `
      <tr>
        <td style="text-align:left;background:var(--bg-subtle);font-weight:700;white-space:nowrap;">${crit.code} · ${crit.short}</td>
        ${cells}
      </tr>
    `;
  }).join('');

  matBody.querySelectorAll('.ahp-cell-input').forEach(inp => {
    inp.addEventListener('input', () => {
      const i = Number(inp.dataset.ahpI);
      const j = Number(inp.dataset.ahpJ);
      const v = Number(inp.value);
      const recipCell = document.getElementById(`ahp-recip-${j}-${i}`);
      if (recipCell) {
        recipCell.textContent = v > 0 ? (1 / v).toFixed(5) : 'Invalid';
      }
    });
  });

  updateAhpStatusCard(ahp);
  renderAhpWeightsChart(ahp);
}

function readAhpMatrixFromDom() {
  const n = 5;
  const mat = Array.from({ length: n }, () => Array(n).fill(1.0));
  for (let i = 0; i < n; i++) {
    for (let j = i + 1; j < n; j++) {
      const inp = document.querySelector(`.ahp-cell-input[data-ahp-i="${i}"][data-ahp-j="${j}"]`);
      const val = Number(inp?.value);
      if (!val || val < 0.1110 || val > 9.0001 || Number.isNaN(val)) {
        throw new Error(`Nilai (${CRITERIA_META[i].code} vs ${CRITERIA_META[j].code}) harus dalam rentang Skala Saaty (0.11111 s/d 9).`);
      }
      mat[i][j] = val;
      mat[j][i] = 1.0 / val;
    }
  }
  return mat;
}

function updateAhpStatusCard(ahp) {
  const ok = ahp.is_consistent;
  const card = document.getElementById('ahpStatusCard');
  const pill = document.getElementById('ahpStatusPill');
  const crEl = document.getElementById('ahpCrVal');
  const saveBtn = document.getElementById('btnSaveAhp');

  card.className = `status-box ${ok ? 'ok' : 'err'}`;
  pill.className = `badge ${ok ? 'badge-ok' : 'badge-err'}`;
  pill.textContent = ahp.status;

  document.getElementById('ahpLambdaVal').textContent = fmtNum(ahp.lambda_max, 4);
  document.getElementById('ahpCiVal').textContent = fmtNum(ahp.ci, 4);
  document.getElementById('ahpRiVal').textContent = fmtNum(ahp.ri, 2);
  crEl.textContent = fmtNum(ahp.cr, 4);
  crEl.style.color = ok ? 'var(--ok-text)' : 'var(--err-text)';
  document.getElementById('ahpStatusMessage').textContent = ahp.message;
  saveBtn.disabled = !ok;
}

function renderAhpWeightsChart(ahp) {
  const ctx = document.getElementById('chartAhpWeights').getContext('2d');
  if (STATE.charts.ahpWeights) STATE.charts.ahpWeights.destroy();

  const values = ahp.criteria_details.map(c => Number((c.weight * 100).toFixed(2)));
  const maxVal = Math.max(...values, 40);
  const yMax = Math.min(100, Math.ceil((maxVal + 12) / 10) * 10);

  STATE.charts.ahpWeights = new Chart(ctx, {
    type: 'bar',
    plugins: [barValueLabelsPlugin],
    data: {
      labels: ahp.criteria_details.map(c => `${c.code} (${c.category})`),
      datasets: [{
        label: 'Bobot Prioritas (%)',
        data: values,
        backgroundColor: ['#1e40af', '#0284c7', '#059669', '#d97706', '#dc2626'],
        borderRadius: 7,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      layout: { padding: { top: 20 } },
      plugins: {
        legend: { display: false },
        barValueLabels: { enabled: true, formatter: v => `${Number(v).toFixed(2)}%` },
        tooltip: { callbacks: { label: c => ` Bobot: ${c.raw}%` } },
      },
      scales: {
        y: {
          beginAtZero: true,
          max: yMax,
          grid: { color: '#f1f5f9' },
          ticks: { callback: v => `${v}%`, font: { size: chartFontSize(11) }, color: '#475569' },
        },
        x: {
          grid: { display: false },
          ticks: { font: { size: chartFontSize(11), weight: '600' }, color: '#0f172a' },
        },
      },
    },
  });
}

async function handlePreviewAhp() {
  try {
    const matrix = readAhpMatrixFromDom();
    const ahp = await apiFetch('/api/ahp/calculate', {
      method: 'POST',
      body: JSON.stringify({ pairwise_matrix: matrix }),
    });
    STATE.ahpPreview = ahp;
    renderAhpCriteriaTable(ahp);
    updateAhpStatusCard(ahp);
    renderAhpWeightsChart(ahp);
    showToast(
      ahp.is_consistent
        ? `Preview AHP KONSISTEN (CR = ${fmtNum(ahp.cr, 4)}). Klik Simpan Bobot AHP untuk menerapkan.`
        : `TIDAK KONSISTEN (CR = ${fmtNum(ahp.cr, 4)} > 0,10). Penyimpanan diblokir.`,
      ahp.is_consistent ? 'success' : 'error'
    );
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function handleDemoInconsistentAhp() {
  const sampleUpper = [
    [0, 1, 7], [0, 2, 0.2], [0, 3, 5], [0, 4, 3],
    [1, 2, 9], [1, 3, 0.33333], [1, 4, 5],
    [2, 3, 7], [2, 4, 0.2],
    [3, 4, 9],
  ];
  sampleUpper.forEach(([i, j, v]) => {
    const inp = document.querySelector(`.ahp-cell-input[data-ahp-i="${i}"][data-ahp-j="${j}"]`);
    if (inp) {
      inp.value = v;
      inp.dispatchEvent(new Event('input'));
    }
  });
  await handlePreviewAhp();
}

async function handleSaveAhp() {
  try {
    const matrix = readAhpMatrixFromDom();
    const res = await apiFetch('/api/ahp', {
      method: 'PUT',
      body: JSON.stringify({ pairwise_matrix: matrix }),
    });
    showToast(res.message, 'success');
    await loadAllData();
  } catch (err) {
    if (err.data?.ahp) {
      renderAhpCriteriaTable(err.data.ahp);
      updateAhpStatusCard(err.data.ahp);
      renderAhpWeightsChart(err.data.ahp);
    }
    showToast(err.message, 'error');
  }
}

async function handleResetAhp() {
  try {
    const res = await apiFetch('/api/ahp/reset', { method: 'POST' });
    showToast(res.message, 'success');
    await loadAllData();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

// --------------------------- TAB 4: AUDIT MANUAL ---------------------------
function renderAuditTab() {
  const { ahp, saw } = STATE.sawData;

  document.getElementById('auditPairwiseBody').innerHTML = ahp.pairwise_matrix.map((row, i) => `
    <tr>
      <td style="font-weight:700;">${ahp.criteria_codes[i]}</td>
      ${row.map(v => `<td class="text-right">${fmtNum(v, 5)}</td>`).join('')}
    </tr>
  `).join('') + `
    <tr style="background:var(--bg-subtle);font-weight:800;">
      <td>Jumlah Kolom</td>
      ${ahp.column_sums.map(v => `<td class="text-right">${fmtNum(v, 5)}</td>`).join('')}
    </tr>
  `;

  document.getElementById('auditNormAhpBody').innerHTML = ahp.normalized_matrix.map((row, i) => `
    <tr>
      <td style="font-weight:700;">${ahp.criteria_codes[i]}</td>
      ${row.map(v => `<td class="text-right">${fmtNum(v, 5)}</td>`).join('')}
      <td class="text-right" style="font-weight:800;color:var(--brand-primary);">${fmtNum(ahp.weights[i], 5)}</td>
    </tr>
  `).join('') + `
    <tr style="background:var(--bg-subtle);font-weight:800;">
      <td>Total</td>
      <td class="text-right">1.00000</td><td class="text-right">1.00000</td>
      <td class="text-right">1.00000</td><td class="text-right">1.00000</td>
      <td class="text-right">1.00000</td>
      <td class="text-right" style="color:var(--brand-primary);">${fmtNum(ahp.weight_sum, 5)}</td>
    </tr>
  `;

  document.getElementById('auditConsistencyBody').innerHTML = ahp.criteria_details.map(c => `
    <tr>
      <td style="font-weight:600;font-family:var(--font-sans);">${c.code} — ${escapeHtml(c.name)}</td>
      <td class="text-right">${fmtNum(c.weight, 5)}</td>
      <td class="text-right">${fmtNum(c.weighted_sum, 5)}</td>
      <td class="text-right" style="font-weight:700;">${fmtNum(c.consistency_vector, 5)}</td>
    </tr>
  `).join('');

  document.getElementById('auditConsistencySummary').innerHTML = `
    <div style="display:flex;justify-content:space-between;"><span>Jumlah Kriteria (n)</span><strong>${ahp.n}</strong></div>
    <div style="display:flex;justify-content:space-between;"><span>&lambda;<sub>maks</sub> = rata-rata(CV)</span><strong>${fmtNum(ahp.lambda_max, 4)}</strong></div>
    <div style="display:flex;justify-content:space-between;"><span>CI = (&lambda;<sub>maks</sub> &minus; n) / (n &minus; 1)</span><strong>${fmtNum(ahp.ci, 4)}</strong></div>
    <div style="display:flex;justify-content:space-between;"><span>RI Saaty (n = ${ahp.n})</span><strong>${fmtNum(ahp.ri, 2)}</strong></div>
    <div style="display:flex;justify-content:space-between;padding-top:10px;border-top:1px solid var(--border-color);font-size:14px;">
      <strong>CR = CI / RI</strong>
      <strong style="color:${ahp.is_consistent ? 'var(--ok-text)' : 'var(--err-text)'};">${fmtNum(ahp.cr, 4)} (${escapeHtml(ahp.status)})</strong>
    </div>
  `;

  document.getElementById('auditExtremeBody').innerHTML = CRITERIA_META.map(c => {
    const ex = saw.extreme_values[c.code];
    const isRp = c.code === 'C1' || c.code === 'C5';
    const minStr = isRp ? fmtRp(ex.min) : ex.min;
    const maxStr = isRp ? fmtRp(ex.max) : ex.max;
    const refStr = ex.reference_type === 'min' ? `min = ${minStr}` : `max = ${maxStr}`;
    return `
      <tr>
        <td style="font-weight:800;color:var(--brand-primary);">${c.code}</td>
        <td style="font-family:var(--font-sans);font-weight:600;">${escapeHtml(ex.name)}</td>
        <td class="text-center"><span class="badge ${ex.category === 'Cost' ? 'badge-err' : 'badge-ok'}">${ex.category}</span></td>
        <td class="text-right">${minStr}</td>
        <td class="text-right">${maxStr}</td>
        <td class="text-right" style="font-weight:700;">${refStr}</td>
      </tr>
    `;
  }).join('');

  const w = saw.weights;
  document.getElementById('auditTop3Formulas').innerHTML = saw.rankings.slice(0, 3).map(r => {
    const nv = r.normalized_values;
    const wv = r.weighted_values;
    return `
      <div class="subtle-panel" style="padding:12px 14px;">
        <div style="display:flex;justify-content:space-between;font-weight:700;margin-bottom:4px;">
          <span>#${r.rank} · ${escapeHtml(r.kode)} (${escapeHtml(r.nama_alternatif)})</span>
          <span class="mono" style="color:var(--brand-primary);">V = ${fmtNum(r.preference_score, 4)}</span>
        </div>
        <div class="mono" style="font-size:12px;color:var(--ink-secondary);">
          r = [${fmtNum(nv.C1)}, ${fmtNum(nv.C2)}, ${fmtNum(nv.C3)}, ${fmtNum(nv.C4)}, ${fmtNum(nv.C5)}]
        </div>
        <div class="mono" style="font-size:12px;color:var(--ink-primary);margin-top:3px;">
          V = (${fmtNum(w[0], 5)}&times;${fmtNum(nv.C1)}) + (${fmtNum(w[1], 5)}&times;${fmtNum(nv.C2)}) + (${fmtNum(w[2], 5)}&times;${fmtNum(nv.C3)}) + (${fmtNum(w[3], 5)}&times;${fmtNum(nv.C4)}) + (${fmtNum(w[4], 5)}&times;${fmtNum(nv.C5)})
          = ${fmtNum(wv.C1)} + ${fmtNum(wv.C2)} + ${fmtNum(wv.C3)} + ${fmtNum(wv.C4)} + ${fmtNum(wv.C5)} = <strong>${fmtNum(r.preference_score, 4)}</strong>
        </div>
      </div>
    `;
  }).join('') + `<p class="section-sub" style="margin:2px 0 0;">Catatan: Perhitungan menggunakan presisi penuh <code class="mono">float64</code> sebelum dibulatkan ke 4 desimal agar bebas akumulasi galat pembulatan per suku.</p>`;

  renderAuditMatrixTable();
}

function renderAuditMatrixTable() {
  const mode = document.getElementById('auditModeSelect').value;
  const q = document.getElementById('auditSearch').value.trim().toLowerCase();
  const rows = STATE.sawData.saw.rankings.filter(r =>
    !q || r.kode.toLowerCase().includes(q) || r.nama_alternatif.toLowerCase().includes(q) || r.provider.toLowerCase().includes(q)
  );

  const colLabels = mode === 'X'
    ? ['C1 Harga (Rp)', 'C2 Area', 'C3 Speed', 'C4 TV Kabel', 'C5 Registrasi (Rp)']
    : mode === 'W'
    ? ['w1·r1 (C1)', 'w2·r2 (C2)', 'w3·r3 (C3)', 'w4·r4 (C4)', 'w5·r5 (C5)']
    : ['r_i1 (C1)', 'r_i2 (C2)', 'r_i3 (C3)', 'r_i4 (C4)', 'r_i5 (C5)'];

  document.getElementById('auditMatrixHead').innerHTML = `
    <tr>
      <th class="text-center">Rank</th>
      <th>Kode</th>
      <th>Nama Alternatif</th>
      ${colLabels.map(l => `<th class="text-right">${l}</th>`).join('')}
      <th class="text-right" style="color:var(--brand-primary);">Skor V<sub>i</sub></th>
    </tr>
  `;

  document.getElementById('auditMatrixBody').innerHTML = rows.map(r => {
    let cells;
    if (mode === 'X') {
      cells = [fmtRp(r.c1_harga_bulanan), r.c2_area, `${r.c3_kecepatan} Mbps`, r.c4_tv_kabel, fmtRp(r.c5_biaya_registrasi)];
    } else if (mode === 'W') {
      cells = ['C1', 'C2', 'C3', 'C4', 'C5'].map(c => fmtNum(r.weighted_values[c], 4));
    } else {
      cells = ['C1', 'C2', 'C3', 'C4', 'C5'].map(c => fmtNum(r.normalized_values[c], 4));
    }
    return `
      <tr>
        <td class="text-center" style="font-weight:700;">#${r.rank}</td>
        <td style="font-weight:700;">${escapeHtml(r.kode)}</td>
        <td style="font-family:var(--font-sans);font-weight:500;">${escapeHtml(r.nama_alternatif)}</td>
        ${cells.map(v => `<td class="text-right">${v}</td>`).join('')}
        <td class="text-right" style="font-weight:800;color:var(--brand-primary);">${fmtNum(r.preference_score, 4)}</td>
      </tr>
    `;
  }).join('');
}

// --------------------------- TAB 5: DECISION ANALYSIS ---------------------------
function populateAnalysisSelectors() {
  const rankings = STATE.sawData.saw.rankings;
  const opts = rankings.map(r =>
    `<option value="${escapeHtml(r.kode)}">#${r.rank} ${escapeHtml(r.kode)} — ${escapeHtml(r.nama_alternatif)} (${fmtNum(r.preference_score, 4)})</option>`
  ).join('');

  const wfSel = document.getElementById('whatIfTarget');
  const gTarget = document.getElementById('goalTarget');
  const gRival = document.getElementById('goalRival');

  wfSel.innerHTML = opts;
  gTarget.innerHTML = opts;
  gRival.innerHTML = opts;

  if (rankings.length >= 2) {
    wfSel.value = rankings[1].kode;
    gTarget.value = rankings[1].kode;
    gRival.value = rankings[0].kode;
  }
  fillWhatIfInputs();
  setSlidersFromWeights(STATE.sawData.ahp.weights_dict);
}

function fillWhatIfInputs() {
  const kode = document.getElementById('whatIfTarget').value;
  const item = STATE.sawData?.saw.rankings.find(r => r.kode === kode);
  if (!item) return;
  document.getElementById('whatIfC1').value = item.c1_harga_bulanan;
  document.getElementById('whatIfC2').value = item.c2_area;
  document.getElementById('whatIfC3').value = item.c3_kecepatan;
  document.getElementById('whatIfC4').value = item.c4_tv_kabel;
  document.getElementById('whatIfC5').value = item.c5_biaya_registrasi;
}

async function handlePresetWhatIfPromo() {
  const sel = document.getElementById('whatIfTarget');
  if ([...sel.options].some(o => o.value === 'A31')) {
    sel.value = 'A31';
    fillWhatIfInputs();
  }
  document.getElementById('whatIfC1').value = 197000;
  document.getElementById('whatIfC5').value = 50000;
  await handleRunWhatIf();
}

async function handleRunWhatIf() {
  const target_kode = document.getElementById('whatIfTarget').value;
  const changes = {
    c1_harga_bulanan: Number(document.getElementById('whatIfC1').value),
    c2_area: Number(document.getElementById('whatIfC2').value),
    c3_kecepatan: Number(document.getElementById('whatIfC3').value),
    c4_tv_kabel: Number(document.getElementById('whatIfC4').value),
    c5_biaya_registrasi: Number(document.getElementById('whatIfC5').value),
  };
  try {
    const res = await apiFetch('/api/analysis/what-if', {
      method: 'POST',
      body: JSON.stringify({ target_kode, changes }),
    });
    const box = document.getElementById('whatIfResultBox');
    const improved = res.rank_improvement > 0;
    const dropped = res.rank_improvement < 0;
    const badgeCls = improved ? 'badge-ok' : dropped ? 'badge-err' : 'badge-neutral';
    const rankDeltaTxt = improved ? `Naik +${res.rank_improvement} posisi` : dropped ? `Turun ${res.rank_improvement} posisi` : 'Peringkat tetap';
    const pctBefore = Math.min(100, Math.round(res.before.preference_score * 100));
    const pctAfter = Math.min(100, Math.round(res.after.preference_score * 100));

    box.innerHTML = `
      <div style="display:flex;flex-direction:column;gap:14px;">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">
          <strong style="font-size:15px;">${escapeHtml(res.target_kode)} — ${escapeHtml(res.nama_alternatif)}</strong>
          <span class="badge ${badgeCls}">${rankDeltaTxt}</span>
        </div>
        <div class="grid-3" style="gap:10px;">
          <div class="sub-tile">
            <div class="spec-label">Sebelum Simulasi</div>
            <div class="mono" style="font-size:20px;font-weight:800;">#${res.before.rank}</div>
            <div class="mono" style="font-size:12px;color:var(--ink-secondary);">V = ${fmtNum(res.before.preference_score, 4)}</div>
          </div>
          <div class="sub-tile" style="background:var(--brand-tint);border-color:var(--brand-border);">
            <div class="spec-label" style="color:var(--brand-primary);">Sesudah Simulasi</div>
            <div class="mono" style="font-size:20px;font-weight:800;color:var(--brand-primary);">#${res.after.rank}</div>
            <div class="mono" style="font-size:12px;color:var(--brand-primary);">V = ${fmtNum(res.after.preference_score, 4)}</div>
          </div>
          <div class="sub-tile">
            <div class="spec-label">Selisih Skor (&Delta;V)</div>
            <div class="mono" style="font-size:20px;font-weight:800;color:${res.score_delta >= 0 ? 'var(--ok-text)' : 'var(--err-text)'};">${res.score_delta >= 0 ? '+' : ''}${fmtNum(res.score_delta, 4)}</div>
            <div class="spec-label">Top #1: <strong>${escapeHtml(res.top_1_after.kode)}</strong></div>
          </div>
        </div>
        <div style="display:flex;flex-direction:column;gap:8px;font-size:12px;">
          <div>
            <div style="display:flex;justify-content:space-between;margin-bottom:3px;"><span>Sebelum (#${res.before.rank})</span><strong class="mono">${fmtNum(res.before.preference_score, 4)}</strong></div>
            <div class="bar-track"><div class="bar-fill" style="width:${pctBefore}%;background:#94a3b8;"></div></div>
          </div>
          <div>
            <div style="display:flex;justify-content:space-between;margin-bottom:3px;"><span>Sesudah (#${res.after.rank})</span><strong class="mono" style="color:var(--brand-primary);">${fmtNum(res.after.preference_score, 4)}</strong></div>
            <div class="bar-track"><div class="bar-fill" style="width:${pctAfter}%;background:var(--brand-primary);"></div></div>
          </div>
        </div>
        <div class="subtle-panel" style="padding:12px;font-size:12.5px;color:var(--ink-primary);">${escapeHtml(res.interpretation)}</div>
      </div>
    `;
  } catch (err) {
    showToast(err.message, 'error');
  }
}

function setSlidersFromWeights(wDict) {
  ['C1', 'C2', 'C3', 'C4', 'C5'].forEach(code => {
    const pct = Number((Number(wDict[code]) * 100).toFixed(1));
    document.getElementById(`slider${code}`).value = pct;
    document.getElementById(`slider${code}Val`).textContent = `${pct.toFixed(1)}%`;
  });
  updateSliderTotalLabel();
}

function updateSliderTotalLabel() {
  const sum = ['C1', 'C2', 'C3', 'C4', 'C5'].reduce((acc, c) => acc + Number(document.getElementById(`slider${c}`).value), 0);
  const badge = document.getElementById('sliderTotalBadge');
  badge.textContent = `Total: ${sum.toFixed(1)}%`;
  const isOk = Math.abs(sum - 100) <= 0.5;
  badge.className = `badge mono ${isOk ? 'badge-ok' : 'badge-warn'}`;
}

function normalizeSliders() {
  const vals = ['C1', 'C2', 'C3', 'C4', 'C5'].map(c => Number(document.getElementById(`slider${c}`).value));
  const sum = vals.reduce((a, b) => a + b, 0);
  if (sum <= 0) {
    setSlidersFromWeights({ C1: 0.2, C2: 0.2, C3: 0.2, C4: 0.2, C5: 0.2 });
    return;
  }
  const norm = {};
  ['C1', 'C2', 'C3', 'C4', 'C5'].forEach((c, idx) => { norm[c] = vals[idx] / sum; });
  setSlidersFromWeights(norm);
}

async function loadAllScenarios() {
  try {
    const res = await apiFetch('/api/analysis/scenarios');
    STATE.scenariosAll = res.scenarios;
    document.getElementById('scenariosSummaryBody').innerHTML = Object.values(res.scenarios).map(s => {
      const sw = s.scenario_weights;
      const wTxt = `${(sw.C1 * 100).toFixed(1)}%, ${(sw.C2 * 100).toFixed(1)}%, ${(sw.C3 * 100).toFixed(1)}%, ${(sw.C4 * 100).toFixed(1)}%, ${(sw.C5 * 100).toFixed(1)}%`;
      return `
        <tr>
          <td style="font-weight:600;">${escapeHtml(s.scenario_name)}</td>
          <td class="mono" style="font-size:12px;color:var(--ink-secondary);">${wTxt}</td>
          <td style="font-weight:700;color:var(--brand-primary);">${escapeHtml(s.top_1_scenario.kode)} — ${escapeHtml(s.top_1_scenario.nama_alternatif)}</td>
          <td class="text-right mono" style="font-weight:700;">${fmtNum(s.top_1_scenario.preference_score, 4)}</td>
          <td class="text-center">
            <span class="badge ${s.rank_reversal_top1 ? 'badge-warn' : 'badge-ok'}">${s.rank_reversal_top1 ? 'Ya (Berubah)' : 'Tidak (Stabil)'}</span>
          </td>
          <td class="text-right mono" style="font-weight:700;">${fmtNum(s.spearman.rho, 4)}</td>
          <td style="color:var(--ink-secondary);">${escapeHtml(s.spearman.interpretation)}</td>
        </tr>
      `;
    }).join('');

    if (!STATE.lastSensitivity && res.scenarios.baseline) {
      displaySensitivityResult(res.scenarios.baseline);
    }
  } catch (err) {
    showToast(`Gagal memuat ringkasan skenario: ${err.message}`, 'error');
  }
}

async function runScenarioPreset(key) {
  document.querySelectorAll('.scenario-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.scenario === key);
  });
  try {
    const res = await apiFetch('/api/analysis/sensitivity', {
      method: 'POST',
      body: JSON.stringify({ scenario_key: key }),
    });
    setSlidersFromWeights(res.scenario_weights);
    displaySensitivityResult(res);
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function runCustomSensitivity() {
  const raw = {};
  let sum = 0;
  ['C1', 'C2', 'C3', 'C4', 'C5'].forEach(c => {
    const v = Number(document.getElementById(`slider${c}`).value);
    raw[c] = v;
    sum += v;
  });
  if (sum <= 0) {
    showToast('Total bobot slider harus > 0%.', 'error');
    return;
  }
  const custom_weights = {};
  ['C1', 'C2', 'C3', 'C4', 'C5'].forEach(c => { custom_weights[c] = raw[c] / sum; });
  setSlidersFromWeights(custom_weights);

  document.querySelectorAll('.scenario-btn').forEach(btn => btn.classList.remove('active'));
  try {
    const res = await apiFetch('/api/analysis/sensitivity', {
      method: 'POST',
      body: JSON.stringify({ custom_weights }),
    });
    displaySensitivityResult(res);
  } catch (err) {
    showToast(err.message, 'error');
  }
}

function displaySensitivityResult(res) {
  STATE.lastSensitivity = res;
  document.getElementById('sensitivityMetaBox').innerHTML = `
    <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">
      <strong style="font-size:14px;">${escapeHtml(res.scenario_name)}</strong>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        <span class="badge ${res.rank_reversal_top1 ? 'badge-warn' : 'badge-ok'}">${res.rank_reversal_top1 ? 'RANK REVERSAL TERDETEKSI' : 'PERINGKAT #1 ROBUST'}</span>
        <span class="badge badge-brand mono">Spearman &rho; = ${fmtNum(res.spearman.rho, 4)}</span>
      </div>
    </div>
    <p style="margin:0;font-size:12.5px;color:var(--ink-secondary);">${escapeHtml(res.interpretation)}</p>
  `;
  renderSensitivityChart(res);
}

function renderSensitivityChart(res) {
  const ctx = document.getElementById('chartSensitivity').getContext('2d');
  if (STATE.charts.sensitivity) STATE.charts.sensitivity.destroy();
  const top10 = res.top_10_comparison;

  STATE.charts.sensitivity = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: top10.map(r => `#${r.scenario_rank} ${r.kode}`),
      datasets: [
        {
          label: 'Skor Baseline AHP',
          data: top10.map(r => Number(r.baseline_score.toFixed(4))),
          backgroundColor: '#cbd5e1',
          borderRadius: 4,
        },
        {
          label: 'Skor Skenario Aktif',
          data: top10.map(r => Number(r.scenario_score.toFixed(4))),
          backgroundColor: '#1e40af',
          borderRadius: 4,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'bottom', labels: { font: { size: chartFontSize(11) }, color: '#0f172a' } },
        tooltip: {
          callbacks: {
            title: items => {
              const row = top10[items[0].dataIndex];
              const shift = row.rank_shift > 0 ? `+${row.rank_shift}` : `${row.rank_shift}`;
              return `${row.kode} — ${row.nama_alternatif} (Base #${row.baseline_rank} -> #${row.scenario_rank}, ${shift})`;
            },
            label: c => ` ${c.dataset.label}: ${Number(c.raw).toFixed(4)}`,
          },
        },
      },
      scales: {
        y: { beginAtZero: true, max: 1, grid: { color: '#f1f5f9' }, ticks: { font: { size: chartFontSize(10.5) }, color: '#475569' } },
        x: { grid: { display: false }, ticks: { font: { size: chartFontSize(10.5), weight: '600' }, color: '#0f172a' } },
      },
    },
  });
}

async function handleRunGoalSeeking() {
  const target_kode = document.getElementById('goalTarget').value;
  const rival_kode = document.getElementById('goalRival').value;
  const criterion_field = document.getElementById('goalCriterion').value;

  try {
    const res = await apiFetch('/api/analysis/goal-seeking', {
      method: 'POST',
      body: JSON.stringify({ target_kode, rival_kode, criterion_field }),
    });
    const box = document.getElementById('goalResultBox');
    const isRp = criterion_field === 'c1_harga_bulanan' || criterion_field === 'c5_biaya_registrasi';
    const fmtVal = v => v == null ? '-' : isRp ? fmtRp(v) : `${Number(v).toLocaleString('id-ID', { maximumFractionDigits: 2 })}`;

    if (!res.feasible) {
      box.innerHTML = `
        <div class="status-box err">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
            <strong style="color:var(--err-text);">Target Tidak Layak Dicapai (Infeasible)</strong>
            <span class="badge badge-err">TIDAK LAYAK</span>
          </div>
          <p style="margin:0;font-size:12.5px;color:var(--err-text);">${escapeHtml(res.interpretation)}</p>
        </div>
      `;
      return;
    }

    if (res.already_ahead) {
      box.innerHTML = `
        <div class="status-box ok">
          <strong style="color:var(--ok-text);">Sudah Unggul:</strong>
          <p style="margin:6px 0 0;font-size:12.5px;color:var(--ok-text);">${escapeHtml(res.interpretation)}</p>
        </div>
      `;
      return;
    }

    const ver = res.verification;
    box.innerHTML = `
      <div style="display:flex;flex-direction:column;gap:12px;">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">
          <strong style="font-size:14.5px;">${escapeHtml(res.target_kode)} (${escapeHtml(res.target_nama)}) &rarr; Salip ${escapeHtml(res.rival_kode)}</strong>
          <span class="badge badge-ok">LAYAK (FEASIBLE)</span>
        </div>
        <div class="grid-3" style="gap:10px;">
          <div class="sub-tile">
            <div class="spec-label">Nilai ${escapeHtml(res.criterion.code)} Saat Ini</div>
            <div class="mono" style="font-size:16px;font-weight:800;">${fmtVal(res.current_value)}</div>
          </div>
          <div class="sub-tile" style="background:var(--warn-bg);border-color:var(--warn-border);">
            <div class="spec-label" style="color:var(--warn-text);">Titik Impas (Break-Even)</div>
            <div class="mono" style="font-size:16px;font-weight:800;color:var(--warn-text);">${fmtVal(res.breakeven_value)}</div>
          </div>
          <div class="sub-tile" style="background:var(--brand-tint);border-color:var(--brand-border);">
            <div class="spec-label" style="color:var(--brand-primary);">Target Rekomendasi</div>
            <div class="mono" style="font-size:16px;font-weight:800;color:var(--brand-primary);">${fmtVal(res.recommended_value)}</div>
            <div class="mono" style="font-size:11px;color:var(--brand-primary);">(${res.delta_percent >= 0 ? '+' : ''}${res.delta_percent}%)</div>
          </div>
        </div>
        ${ver ? `
          <div class="status-box ok" style="padding:11px 14px;display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;font-size:12.5px;">
            <strong style="color:var(--ok-text);">Verifikasi SAW Aktual:</strong>
            <span class="mono" style="font-weight:700;color:var(--ok-text);">
              ${escapeHtml(res.target_kode)} = Rank #${ver.target_rank_after} (V = ${fmtNum(ver.target_score_after, 4)}) vs ${escapeHtml(res.rival_kode)} = Rank #${ver.rival_rank_after} (V = ${fmtNum(ver.rival_score_after, 4)})
            </span>
          </div>
        ` : ''}
        <div class="subtle-panel" style="padding:12px;font-size:12.5px;">${escapeHtml(res.interpretation)}</div>
      </div>
    `;
  } catch (err) {
    showToast(err.message, 'error');
  }
}

// --------------------------- EVENT LISTENERS ---------------------------
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => switchTab(btn.dataset.tab));
  });

  document.getElementById('btnToggleSidebar').addEventListener('click', () => {
    document.body.classList.toggle('sidebar-collapsed');
    setTimeout(rerenderVisibleCharts, 200);
  });
  document.getElementById('btnMobileMenu').addEventListener('click', () => {
    document.body.classList.toggle('mobile-nav-open');
  });

  document.getElementById('btnPresentationMode').addEventListener('click', () => togglePresentationMode());
  document.getElementById('btnExitPresentation').addEventListener('click', () => togglePresentationMode(false));
  document.getElementById('btnRefreshAll').addEventListener('click', loadAllData);
  document.getElementById('btnWarningReset').addEventListener('click', handleResetAlternatives);

  // Keyboard shortcuts: P = Presentation mode, Escape = close modals
  document.addEventListener('keydown', (e) => {
    const tag = (e.target?.tagName || '').toUpperCase();
    if (e.key === 'Escape') {
      closeAltModal();
      closeConfirmDialog(false);
      document.body.classList.remove('mobile-nav-open');
    } else if ((e.key === 'p' || e.key === 'P') && !e.ctrlKey && !e.metaKey && !e.altKey && !['INPUT', 'TEXTAREA', 'SELECT'].includes(tag)) {
      togglePresentationMode();
    }
  });

  // Tab 1 controls
  document.getElementById('dashSearch').addEventListener('input', renderDashboardRankingTable);
  document.getElementById('dashProviderFilter').addEventListener('change', renderDashboardRankingTable);
  document.getElementById('radarSelectA').addEventListener('change', renderRadarChart);
  document.getElementById('radarSelectB').addEventListener('change', renderRadarChart);

  // Tab 2 controls
  document.getElementById('dataSearch').addEventListener('input', renderAlternativesTable);
  document.getElementById('dataProviderFilter').addEventListener('change', renderAlternativesTable);
  document.getElementById('btnOpenAddModal').addEventListener('click', openCreateModal);
  document.getElementById('btnCloseAltModal').addEventListener('click', closeAltModal);
  document.getElementById('btnCancelAltModal').addEventListener('click', closeAltModal);
  document.getElementById('altForm').addEventListener('submit', handleAltFormSubmit);
  document.getElementById('btnResetData').addEventListener('click', handleResetAlternatives);
  document.getElementById('btnExportCsv').addEventListener('click', () => {
    window.location.href = '/api/alternatives/export/csv';
  });
  document.getElementById('btnTriggerImportCsv').addEventListener('click', () => {
    document.getElementById('inputImportCsv').click();
  });
  document.getElementById('inputImportCsv').addEventListener('change', handleImportCsvFile);

  // Confirm modal controls
  document.getElementById('btnCloseConfirmModal').addEventListener('click', () => closeConfirmDialog(false));
  document.getElementById('btnCancelConfirm').addEventListener('click', () => closeConfirmDialog(false));
  document.getElementById('btnAcceptConfirm').addEventListener('click', () => closeConfirmDialog(true));

  // Tab 3 controls
  document.getElementById('btnPreviewAhp').addEventListener('click', handlePreviewAhp);
  document.getElementById('btnSaveAhp').addEventListener('click', handleSaveAhp);
  document.getElementById('btnResetAhp').addEventListener('click', handleResetAhp);
  document.getElementById('btnTestInconsistent').addEventListener('click', handleDemoInconsistentAhp);

  // Tab 4 controls
  document.getElementById('auditSearch').addEventListener('input', renderAuditMatrixTable);
  document.getElementById('auditModeSelect').addEventListener('change', renderAuditMatrixTable);

  // Tab 5 controls
  document.getElementById('whatIfTarget').addEventListener('change', fillWhatIfInputs);
  document.getElementById('btnResetWhatIfFields').addEventListener('click', fillWhatIfInputs);
  document.getElementById('btnRunWhatIf').addEventListener('click', handleRunWhatIf);
  document.getElementById('btnPresetWhatIfPromo').addEventListener('click', handlePresetWhatIfPromo);

  document.querySelectorAll('.scenario-btn').forEach(btn => {
    btn.addEventListener('click', () => runScenarioPreset(btn.dataset.scenario));
  });
  ['C1', 'C2', 'C3', 'C4', 'C5'].forEach(code => {
    document.getElementById(`slider${code}`).addEventListener('input', (e) => {
      document.getElementById(`slider${code}Val`).textContent = `${Number(e.target.value).toFixed(1)}%`;
      updateSliderTotalLabel();
    });
  });
  document.getElementById('btnNormalizeSliders').addEventListener('click', normalizeSliders);
  document.getElementById('btnRunCustomSensitivity').addEventListener('click', runCustomSensitivity);
  document.getElementById('btnRunGoalSeeking').addEventListener('click', handleRunGoalSeeking);

  loadAllData();
});
