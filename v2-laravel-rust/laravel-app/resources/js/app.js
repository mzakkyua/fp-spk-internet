import Chart from 'chart.js/auto';

// Disable default bar-grow animation so charts paint cleanly on tab switch and low-motion setups.
Chart.defaults.animation = false;

const barValueLabelPlugin = {
    id: 'barValueLabels',
    afterDatasetsDraw(chart) {
        const opts = chart.options.plugins?.barValueLabels;
        if (!opts || !opts.enabled) return;
        const { ctx } = chart;
        const isHorizontal = chart.options.indexAxis === 'y';
        const fmt =
            opts.mode === 'percent'
                ? (v) => `${Number(v).toFixed(2)}%`
                : (v) => Number(v).toFixed(4);
        ctx.save();
        ctx.font = '600 11px ui-monospace, Cascadia Mono, SFMono-Regular, Menlo, monospace';
        ctx.fillStyle = '#161E1B';
        const meta = chart.getDatasetMeta(0);
        if (!meta || !meta.data) return;
        meta.data.forEach((el, i) => {
            const val = chart.data.datasets[0].data[i];
            if (val === undefined || val === null) return;
            if (isHorizontal) {
                ctx.textAlign = 'left';
                ctx.textBaseline = 'middle';
                ctx.fillText(fmt(val), el.x + 8, el.y);
            } else {
                ctx.textAlign = 'center';
                ctx.textBaseline = 'bottom';
                ctx.fillText(fmt(val), el.x, el.y - 5);
            }
        });
        ctx.restore();
    },
};
Chart.register(barValueLabelPlugin);

const state = {
    saw: null,
    ahp: null,
    alternatives: [],
    providers: [],
    ahpDraft: null,
    ahpPreview: null,
    activeTab: 'dashboard',
    activeScenario: 'baseline',
    lastFocusedEl: null,
    charts: {
        top10: null,
        radar: null,
        ahp: null,
        sensitivity: null,
    },
    confirmResolve: null,
};

const TAB_TITLES = {
    dashboard: 'Dashboard & Rekomendasi ISP',
    data: 'Data Alternatif Paket ISP',
    ahp: 'Kriteria & Pembobotan AHP',
    audit: 'Audit Perhitungan Manual (AHP + SAW)',
    analysis: 'Simulasi Decision Analysis',
};

const INCONSISTENT_DEMO_MATRIX = [
    [1, 7, 0.2, 5, 3],
    [1 / 7, 1, 9, 1 / 3, 5],
    [5, 1 / 9, 1, 7, 0.2],
    [0.2, 3, 1 / 7, 1, 9],
    [1 / 3, 0.2, 5, 1 / 9, 1],
];

const $ = (id) => document.getElementById(id);
const fmtRp = (v) => `Rp ${Math.round(Number(v)).toLocaleString('id-ID')}`;
const fmt4 = (v) => Number(v).toFixed(4);
const fmt5 = (v) => Number(v).toFixed(5);
const esc = (s) =>
    String(s ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');

function setLoading(active, text = 'Memuat data paket ISP dan menghitung AHP serta SAW melalui Rust Engine...') {
    const banner = $('loadingBanner');
    if (!banner) return;
    $('loadingBannerText').textContent = text;
    banner.classList.toggle('hidden', !active);
}

function setErrorPanel(message = null) {
    const banner = $('errorBanner');
    if (!banner) return;
    if (message) {
        $('errorBannerText').textContent = message;
        banner.classList.remove('hidden');
    } else {
        banner.classList.add('hidden');
    }
}

function showToast(message, type = 'info') {
    const colors = {
        ok: 'bg-[#1E5245] text-white border-[#163E34]',
        error: 'bg-[#991B1B] text-white border-[#7F1D1D]',
        warn: 'bg-[#78350F] text-white border-[#5C280B]',
        info: 'bg-[#14231F] text-white border-[#243832]',
    };
    const stack = $('toastStack');
    const el = document.createElement('div');
    el.setAttribute('role', type === 'error' ? 'alert' : 'status');
    el.className = `pointer-events-auto rounded-lg border px-4 py-3 text-xs sm:text-sm font-medium shadow-lg flex items-start justify-between gap-3 ${colors[type] || colors.info}`;
    el.innerHTML = `<span class="leading-relaxed">${esc(message)}</span><button type="button" aria-label="Tutup notifikasi" class="min-w-8 min-h-8 -my-1 -mr-1 inline-flex items-center justify-center rounded hover:bg-white/15 font-bold text-base leading-none">&times;</button>`;
    el.querySelector('button').onclick = () => el.remove();
    stack.appendChild(el);
    setTimeout(() => el.remove(), 5000);
}

function askConfirm(title, body) {
    return new Promise((resolve) => {
        state.lastFocusedEl = document.activeElement;
        state.confirmResolve = resolve;
        $('confirmTitle').textContent = title;
        $('confirmBody').textContent = body;
        $('confirmModal').classList.remove('hidden');
        $('confirmModal').classList.add('flex');
        $('btnConfirmCancel').focus();
    });
}

function closeConfirm(val) {
    $('confirmModal').classList.add('hidden');
    $('confirmModal').classList.remove('flex');
    if (state.confirmResolve) {
        state.confirmResolve(val);
        state.confirmResolve = null;
    }
    if (state.lastFocusedEl && typeof state.lastFocusedEl.focus === 'function') {
        state.lastFocusedEl.focus();
        state.lastFocusedEl = null;
    }
}

async function apiJson(url, options = {}) {
    const csrf = document.querySelector('meta[name="csrf-token"]')?.content || '';
    const isForm = options.body instanceof FormData;
    const headers = {
        Accept: 'application/json',
        'X-CSRF-TOKEN': csrf,
        ...(isForm ? {} : { 'Content-Type': 'application/json' }),
        ...(options.headers || {}),
    };
    const res = await fetch(url, { ...options, headers });
    const data = await res.json().catch(() => ({}));
    if (data && typeof data.engine_ms === 'number') {
        $('metaRustSpeed').textContent = `${Number(data.engine_ms).toFixed(1)} ms`;
    }
    if (!res.ok) {
        const msg =
            data.message ||
            (data.errors ? Object.values(data.errors).flat().join(' ') : null) ||
            `Permintaan gagal dengan kode HTTP ${res.status}.`;
        const err = new Error(msg);
        err.payload = data;
        err.status = res.status;
        throw err;
    }
    return data;
}

async function loadAllData(silent = false) {
    setLoading(true);
    setErrorPanel(null);
    try {
        const [sawPayload, altPayload] = await Promise.all([
            apiJson('/api/saw'),
            apiJson('/api/alternatives'),
        ]);
        state.saw = sawPayload.saw;
        state.ahp = sawPayload.ahp;
        state.alternatives = altPayload.alternatives;
        state.providers = altPayload.providers;
        state.ahpDraft = state.ahp.pairwise_matrix.map((row) => [...row]);
        state.ahpPreview = state.ahp;

        updateHeaderAndBanners(sawPayload.warning);
        populateProviderFilters();
        renderDashboard();
        renderAlternativesTable();
        renderAhpTab(state.ahp);
        renderAuditTab();
        populateSimulationSelectors();

        if (!silent) {
            loadScenariosTable();
        }
    } catch (e) {
        setErrorPanel(`Koneksi ke API Laravel atau Rust Engine terganggu: ${e.message}`);
        showToast(`Gagal memuat data: ${e.message}`, 'error');
    } finally {
        setLoading(false);
    }
}

function updateHeaderAndBanners(warning) {
    const total = state.alternatives.length;
    const cr = state.ahp.cr;
    const ok = state.ahp.is_consistent;
    const top1 = state.saw.summary.top_alternative;

    $('metaAltCount').textContent = `${total} paket (${state.providers.length} provider)`;
    const crEl = $('metaCrStatus');
    crEl.textContent = `CR ${fmt4(cr)} (${ok ? 'KONSISTEN' : 'TIDAK KONSISTEN'})`;
    crEl.className = `font-num ${ok ? 'text-[var(--accent)]' : 'text-[var(--danger)]'}`;
    $('metaTop1').textContent = `${top1.kode} (${fmt4(top1.preference_score)})`;

    if (warning) {
        $('warningBannerText').textContent = warning;
        $('warningBanner').classList.remove('hidden');
    } else {
        $('warningBanner').classList.add('hidden');
    }
}

function populateProviderFilters() {
    const opts =
        `<option value="all">Semua Provider (${state.providers.length})</option>` +
        state.providers.map((p) => `<option value="${esc(p)}">${esc(p)}</option>`).join('');
    ['dashProviderFilter', 'dataProviderFilter'].forEach((id) => {
        const el = $(id);
        const prev = el.value;
        el.innerHTML = opts;
        if ([...el.options].some((o) => o.value === prev)) el.value = prev;
    });
}

function renderDashboard() {
    const { summary, rankings } = state.saw;
    const top1 = rankings[0];
    const ru = summary.runner_up;

    if (!top1) return;

    $('heroKodeBadge').textContent = `${top1.kode} | Rank #1`;
    $('heroTop1Name').textContent = top1.nama_alternatif;
    $('heroTop1Provider').textContent = top1.provider;
    $('heroTop1Score').textContent = fmt4(top1.preference_score);
    $('heroTop1Gap').textContent = ru
        ? `Unggul +${fmt4(summary.score_gap_top2)} dari ${ru.kode} (${fmt4(ru.preference_score)})`
        : 'Alternatif tunggal';

    $('heroSpecGrid').innerHTML = [
        ['C1 Harga/Bln', fmtRp(top1.c1_harga_bulanan)],
        ['C2 Area', `${top1.c2_area} / 100`],
        ['C3 Kecepatan', `${top1.c3_kecepatan} Mbps`],
        ['C4 TV Kabel', `${top1.c4_tv_kabel} / 100`],
        ['C5 Registrasi', fmtRp(top1.c5_biaya_registrasi)],
    ]
        .map(
            ([label, val]) => `
        <div class="rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-2.5">
            <dt class="text-[11px] font-medium text-[var(--ink-secondary)]">${label}</dt>
            <dd class="font-num font-bold text-[var(--ink-primary)] mt-0.5">${val}</dd>
        </div>`
        )
        .join('');

    $('heroModelFootnote').textContent = `Evaluasi ${summary.total_alternatives} paket (${state.providers.length} provider) pada matriks AHP konsisten CR = ${fmt4(state.ahp.cr)} (batas <= 0,10).`;

    // Render challengers #2 and #3 with direct comparison gap against #1.
    $('challengersStack').innerHTML = rankings
        .slice(1, 3)
        .map((r, idx) => {
            const num = String(idx + 2).padStart(2, '0');
            const gap = top1.preference_score - r.preference_score;
            return `
            <article class="editorial-card p-4 sm:p-5 flex-1 flex flex-col justify-between gap-3">
                <div class="flex items-start justify-between gap-3">
                    <div class="min-w-0">
                        <div class="font-num text-xs font-bold text-[var(--ink-secondary)]">${num} / Peringkat #${r.rank} (${esc(r.kode)})</div>
                        <h3 class="font-editorial text-lg font-bold text-[var(--ink-primary)] leading-snug mt-0.5">${esc(r.nama_alternatif)}</h3>
                        <div class="text-xs font-semibold text-[var(--accent)]">${esc(r.provider)}</div>
                    </div>
                    <div class="text-right shrink-0">
                        <div class="font-num text-xl font-extrabold text-[var(--ink-primary)]">${fmt4(r.preference_score)}</div>
                        <div class="font-num text-xs text-[var(--ink-secondary)]">Selisih -${fmt4(gap)}</div>
                    </div>
                </div>
                <div class="pt-3 border-t border-[var(--border-subtle)] flex items-center justify-between gap-2 flex-wrap text-xs font-num text-[var(--ink-secondary)]">
                    <span>Harga: <strong class="text-[var(--ink-primary)]">${fmtRp(r.c1_harga_bulanan)}</strong></span>
                    <span>Speed: <strong class="text-[var(--ink-primary)]">${r.c3_kecepatan} Mbps</strong></span>
                    <span>Area: <strong class="text-[var(--ink-primary)]">${r.c2_area}</strong></span>
                    <span>Reg: <strong class="text-[var(--ink-primary)]">${fmtRp(r.c5_biaya_registrasi)}</strong></span>
                </div>
            </article>`;
        })
        .join('');

    renderTop10Chart(rankings.slice(0, 10));
    populateRadarSelectors(rankings);
    renderDashboardTable();
}

function renderTop10Chart(top10) {
    const ctx = $('chartTop10');
    if (state.charts.top10) state.charts.top10.destroy();
    const maxScore = Math.max(...top10.map((r) => r.preference_score), 0.7);
    const barColors = top10.map((_, i) =>
        i === 0 ? '#1E5245' : i === 1 ? '#366D5E' : i === 2 ? '#598A7C' : '#9EAAA4'
    );

    state.charts.top10 = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: top10.map((r) => `#${r.rank} ${r.kode} | ${r.nama_alternatif}`),
            datasets: [
                {
                    label: 'Skor SAW (Vi)',
                    data: top10.map((r) => Number(r.preference_score.toFixed(4))),
                    backgroundColor: barColors,
                    borderRadius: 4,
                    barThickness: 19,
                },
            ],
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            layout: { padding: { right: 56 } },
            plugins: {
                legend: { display: false },
                barValueLabels: { enabled: true, mode: 'score4' },
                tooltip: {
                    callbacks: {
                        label: (c) => `Skor Vi: ${Number(c.raw).toFixed(4)}`,
                    },
                },
            },
            scales: {
                x: {
                    min: 0,
                    max: Math.min(1, Math.ceil((maxScore + 0.08) * 10) / 10),
                    grid: { color: '#E8E4DA' },
                    ticks: { font: { family: 'ui-monospace, monospace', size: 11 }, color: '#44524C' },
                },
                y: {
                    grid: { display: false },
                    ticks: { font: { size: 11, weight: '600' }, color: '#161E1B' },
                },
            },
        },
    });
}

function populateRadarSelectors(rankings) {
    const options = rankings
        .map((r) => `<option value="${esc(r.kode)}">#${r.rank} ${esc(r.kode)}: ${esc(r.nama_alternatif)}</option>`)
        .join('');
    const selA = $('radarSelectA');
    const selB = $('radarSelectB');
    const prevA = selA.value;
    const prevB = selB.value;
    selA.innerHTML = options;
    selB.innerHTML = options;
    selA.value = rankings.some((r) => r.kode === prevA) ? prevA : rankings[0]?.kode || '';
    selB.value = rankings.some((r) => r.kode === prevB) ? prevB : rankings[1]?.kode || '';
    renderRadarChart();
}

function renderRadarChart() {
    if (!state.saw) return;
    const map = Object.fromEntries(state.saw.rankings.map((r) => [r.kode, r]));
    const a = map[$('radarSelectA').value];
    const b = map[$('radarSelectB').value];
    if (!a || !b) return;

    const ctx = $('chartRadar');
    if (state.charts.radar) state.charts.radar.destroy();
    const codes = ['C1', 'C2', 'C3', 'C4', 'C5'];

    state.charts.radar = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['C1 Harga (Cost)', 'C2 Area', 'C3 Kecepatan', 'C4 TV Kabel', 'C5 Registrasi (Cost)'],
            datasets: [
                {
                    label: `${a.kode} (${fmt4(a.preference_score)})`,
                    data: codes.map((c) => Number(a.normalized_values[c].toFixed(4))),
                    borderColor: '#1E5245',
                    backgroundColor: 'rgba(30, 82, 69, 0.14)',
                    borderWidth: 2.3,
                    pointRadius: 3.5,
                },
                {
                    label: `${b.kode} (${fmt4(b.preference_score)})`,
                    data: codes.map((c) => Number(b.normalized_values[c].toFixed(4))),
                    borderColor: '#78350F',
                    backgroundColor: 'rgba(120, 53, 15, 0.08)',
                    borderWidth: 2.3,
                    borderDash: [6, 4],
                    pointRadius: 3.5,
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
                    ticks: { stepSize: 0.25, backdropColor: 'transparent', font: { size: 10 }, color: '#44524C' },
                    pointLabels: { font: { size: 11, weight: '600' }, color: '#161E1B' },
                    grid: { color: '#D8D4C9' },
                },
            },
            plugins: {
                legend: { position: 'bottom', labels: { boxWidth: 14, font: { size: 11, weight: '600' }, color: '#161E1B' } },
            },
        },
    });
}

function emptyTableRow(colspan, message, resetId) {
    return `<tr><td colspan="${colspan}" class="px-6 py-10 text-center">
        <div class="space-y-3">
            <p class="text-sm font-medium text-[var(--ink-secondary)]">${esc(message)}</p>
            <button id="${resetId}" type="button" class="btn-secondary">Reset Filter</button>
        </div>
    </td></tr>`;
}

function renderDashboardTable() {
    if (!state.saw) return;
    const q = $('dashSearch').value.trim().toLowerCase();
    const prov = $('dashProviderFilter').value;
    const filtered = state.saw.rankings.filter((r) => {
        if (prov !== 'all' && r.provider !== prov) return false;
        if (!q) return true;
        return (
            r.kode.toLowerCase().includes(q) ||
            r.nama_alternatif.toLowerCase().includes(q) ||
            r.provider.toLowerCase().includes(q)
        );
    });

    $('dashTableMeta').textContent = `Menampilkan ${filtered.length} dari ${state.saw.rankings.length} paket alternatif.`;
    if (filtered.length === 0) {
        $('dashRankingBody').innerHTML = emptyTableRow(
            10,
            'Tidak ada paket yang cocok dengan filter pencarian saat ini.',
            'btnResetDashFilter'
        );
        $('btnResetDashFilter').onclick = () => {
            $('dashSearch').value = '';
            $('dashProviderFilter').value = 'all';
            renderDashboardTable();
        };
        return;
    }

    $('dashRankingBody').innerHTML = filtered
        .map((r) => {
            const rankCls =
                r.rank === 1
                    ? 'bg-[var(--accent)] text-white'
                    : r.rank <= 3
                      ? 'bg-[var(--accent-soft)] text-[var(--accent-hover)] border border-[#b8d3c9]'
                      : 'bg-[var(--surface-subtle)] text-[var(--ink-secondary)]';
            return `
            <tr class="hover:bg-[var(--surface-canvas)] transition">
                <td class="px-4 py-2.5 text-center"><span class="inline-flex items-center justify-center min-w-7 h-7 px-1.5 rounded text-xs font-bold font-num ${rankCls}">${r.rank}</span></td>
                <td class="px-4 py-2.5 font-num font-bold text-[var(--ink-primary)]">${esc(r.kode)}</td>
                <td class="px-4 py-2.5 font-semibold text-[var(--ink-primary)]">${esc(r.nama_alternatif)}</td>
                <td class="px-4 py-2.5 text-[var(--ink-secondary)] font-medium">${esc(r.provider)}</td>
                <td class="px-4 py-2.5 text-right font-num">${fmtRp(r.c1_harga_bulanan)}</td>
                <td class="px-4 py-2.5 text-right font-num">${r.c2_area}</td>
                <td class="px-4 py-2.5 text-right font-num">${r.c3_kecepatan} Mbps</td>
                <td class="px-4 py-2.5 text-right font-num">${r.c4_tv_kabel}</td>
                <td class="px-4 py-2.5 text-right font-num">${fmtRp(r.c5_biaya_registrasi)}</td>
                <td class="px-4 py-2.5 text-right font-num font-extrabold text-[var(--accent)]">${fmt4(r.preference_score)}</td>
            </tr>`;
        })
        .join('');
}

function renderAlternativesTable() {
    const q = $('dataSearch').value.trim().toLowerCase();
    const prov = $('dataProviderFilter').value;
    const filtered = state.alternatives.filter((a) => {
        if (prov !== 'all' && a.provider !== prov) return false;
        if (!q) return true;
        return (
            a.kode.toLowerCase().includes(q) ||
            a.nama_alternatif.toLowerCase().includes(q) ||
            a.provider.toLowerCase().includes(q)
        );
    });

    $('dataCountLabel').textContent = `Menampilkan ${filtered.length} dari ${state.alternatives.length} data alternatif`;
    if (filtered.length === 0) {
        $('dataAlternativesBody').innerHTML = emptyTableRow(
            9,
            'Tidak ada data alternatif yang cocok dengan pencarian atau provider yang dipilih.',
            'btnResetDataFilter'
        );
        $('btnResetDataFilter').onclick = () => {
            $('dataSearch').value = '';
            $('dataProviderFilter').value = 'all';
            renderAlternativesTable();
        };
        return;
    }

    $('dataAlternativesBody').innerHTML = filtered
        .map(
            (a) => `
        <tr class="hover:bg-[var(--surface-canvas)] transition">
            <td class="px-4 py-2.5 font-num font-bold text-[var(--ink-primary)]">${esc(a.kode)}</td>
            <td class="px-4 py-2.5 font-semibold text-[var(--ink-primary)]">${esc(a.nama_alternatif)}</td>
            <td class="px-4 py-2.5 text-[var(--ink-secondary)] font-medium">${esc(a.provider)}</td>
            <td class="px-4 py-2.5 text-right font-num">${fmtRp(a.c1_harga_bulanan)}</td>
            <td class="px-4 py-2.5 text-right font-num">${a.c2_area}</td>
            <td class="px-4 py-2.5 text-right font-num">${a.c3_kecepatan} Mbps</td>
            <td class="px-4 py-2.5 text-right font-num">${a.c4_tv_kabel}</td>
            <td class="px-4 py-2.5 text-right font-num">${fmtRp(a.c5_biaya_registrasi)}</td>
            <td class="px-4 py-2 text-center admin-only">
                <div class="inline-flex items-center gap-2">
                    <button type="button" data-edit="${esc(a.kode)}" class="btn-secondary px-3 text-xs">Edit</button>
                    <button type="button" data-del="${esc(a.kode)}" class="btn-danger px-3 text-xs">Hapus</button>
                </div>
            </td>
        </tr>`
        )
        .join('');

    $('dataAlternativesBody').querySelectorAll('[data-edit]').forEach((btn) => {
        btn.onclick = () => openAltModal('edit', btn.dataset.edit);
    });
    $('dataAlternativesBody').querySelectorAll('[data-del]').forEach((btn) => {
        btn.onclick = () => deleteAlternative(btn.dataset.del);
    });
}

function openAltModal(mode, kode = null) {
    state.lastFocusedEl = document.activeElement;
    $('altFormMode').value = mode;
    const kodeEl = $('formKode');
    if (mode === 'edit' && kode) {
        const alt = state.alternatives.find((a) => a.kode === kode);
        if (!alt) return;
        $('altModalTitle').textContent = `Edit Alternatif ${alt.kode}`;
        kodeEl.value = alt.kode;
        kodeEl.disabled = true;
        $('formProvider').value = alt.provider;
        $('formNama').value = alt.nama_alternatif;
        $('formC1').value = alt.c1_harga_bulanan;
        $('formC2').value = alt.c2_area;
        $('formC3').value = alt.c3_kecepatan;
        $('formC4').value = alt.c4_tv_kabel;
        $('formC5').value = alt.c5_biaya_registrasi;
    } else {
        $('altModalTitle').textContent = 'Tambah Alternatif Paket ISP';
        $('altForm').reset();
        kodeEl.disabled = false;
    }
    $('altModal').classList.remove('hidden');
    $('altModal').classList.add('flex');
    (mode === 'edit' ? $('formProvider') : kodeEl).focus();
}

function closeAltModal() {
    $('altModal').classList.add('hidden');
    $('altModal').classList.remove('flex');
    if (state.lastFocusedEl && typeof state.lastFocusedEl.focus === 'function') {
        state.lastFocusedEl.focus();
        state.lastFocusedEl = null;
    }
}

async function submitAltForm(e) {
    e.preventDefault();
    const mode = $('altFormMode').value;
    const payload = {
        kode: $('formKode').value.trim().toUpperCase(),
        provider: $('formProvider').value.trim(),
        nama_alternatif: $('formNama').value.trim(),
        c1_harga_bulanan: Number($('formC1').value),
        c2_area: Number($('formC2').value),
        c3_kecepatan: Number($('formC3').value),
        c4_tv_kabel: Number($('formC4').value),
        c5_biaya_registrasi: Number($('formC5').value),
    };
    try {
        if (mode === 'edit') {
            await apiJson(`/api/alternatives/${encodeURIComponent(payload.kode)}`, {
                method: 'PUT',
                body: JSON.stringify(payload),
            });
            showToast(`Paket ${payload.kode} berhasil diperbarui.`, 'ok');
        } else {
            await apiJson('/api/alternatives', {
                method: 'POST',
                body: JSON.stringify(payload),
            });
            showToast(`Paket ${payload.kode} berhasil ditambahkan ke MySQL.`, 'ok');
        }
        closeAltModal();
        await loadAllData();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function deleteAlternative(kode) {
    const ok = await askConfirm(
        'Hapus Alternatif Paket ISP?',
        `Alternatif ${kode} akan dihapus dari MySQL dan seluruh peringkat SAW akan dihitung ulang oleh Rust Engine.`
    );
    if (!ok) return;
    try {
        const res = await apiJson(`/api/alternatives/${encodeURIComponent(kode)}`, { method: 'DELETE' });
        showToast(res.message, 'ok');
        await loadAllData();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function renderAhpTab(ahpData) {
    state.ahpPreview = ahpData;
    const details = ahpData.criteria_details;

    $('ahpCriteriaBody').innerHTML =
        details
            .map(
                (c) => `
        <tr class="hover:bg-[var(--surface-canvas)]">
            <td class="px-4 py-2.5 font-num font-bold text-[var(--ink-primary)]">${esc(c.code)}</td>
            <td class="px-4 py-2.5 font-semibold text-[var(--ink-primary)]">${esc(c.name)}</td>
            <td class="px-4 py-2.5 text-center">
                <span class="status-chip ${c.category === 'Cost' ? 'status-chip-warn' : 'status-chip-ok'}">${esc(c.category)}</span>
            </td>
            <td class="px-4 py-2.5 text-[var(--ink-secondary)]">${esc(c.unit)}</td>
            <td class="px-4 py-2.5 text-right font-num font-bold text-[var(--accent)]">${fmt5(c.weight)}</td>
            <td class="px-4 py-2.5 text-right font-num font-bold text-[var(--ink-primary)]">${Number(c.weight_percent).toFixed(2)}%</td>
        </tr>`
            )
            .join('') +
        `<tr class="bg-[var(--surface-subtle)] font-bold border-t border-[var(--border-subtle)]">
            <td colspan="4" class="px-4 py-2.5 text-right text-[var(--ink-primary)]">Total Bobot Prioritas (&Sigma;w<sub>j</sub>)</td>
            <td class="px-4 py-2.5 text-right font-num text-[var(--ink-primary)]">${fmt5(ahpData.weight_sum)}</td>
            <td class="px-4 py-2.5 text-right font-num text-[var(--accent)]">100.00%</td>
        </tr>`;

    renderAhpMatrixInputs(ahpData.pairwise_matrix);
    renderAhpConsistencyCard(ahpData);
    renderAhpWeightsChart(details);
}

function renderAhpMatrixInputs(matrix) {
    const labels = [
        'C1: Harga Bulanan',
        'C2: Area Didukung',
        'C3: Kecepatan',
        'C4: TV Kabel',
        'C5: Biaya Registrasi',
    ];
    const codes = ['C1', 'C2', 'C3', 'C4', 'C5'];
    $('ahpMatrixBody').innerHTML = matrix
        .map((row, i) => {
            const cells = row
                .map((val, j) => {
                    if (i === j) {
                        return `<td class="px-2 py-2 text-center font-num font-bold bg-[var(--surface-subtle)] text-[var(--ink-primary)]">1.00000</td>`;
                    }
                    if (j > i) {
                        const cleanVal = Number(val).toFixed(5).replace(/0+$/, '').replace(/\.$/, '');
                        return `<td class="px-1 py-1.5 text-center">
                            <input data-i="${i}" data-j="${j}" aria-label="Perbandingan ${codes[i]} terhadap ${codes[j]}" type="number" step="0.00001" min="0.11111" max="9" value="${cleanVal}" class="ahp-cell w-20 min-h-11 text-center text-xs font-num font-bold text-[var(--ink-primary)] bg-[var(--accent-soft)] border border-[var(--border-control)] rounded-md px-1.5 py-1 focus:bg-white" />
                        </td>`;
                    }
                    return `<td id="recip-${i}-${j}" class="px-2 py-2 text-center font-num text-[var(--ink-secondary)]">${fmt5(val)}</td>`;
                })
                .join('');
            return `<tr><td class="px-3 py-2 font-semibold text-[var(--ink-primary)] whitespace-nowrap">${labels[i]}</td>${cells}</tr>`;
        })
        .join('');

    $('ahpMatrixBody').querySelectorAll('.ahp-cell').forEach((inp) => {
        inp.oninput = () => {
            const i = Number(inp.dataset.i);
            const j = Number(inp.dataset.j);
            const v = Number(inp.value);
            if (v > 0) {
                state.ahpDraft[i][j] = v;
                state.ahpDraft[j][i] = 1 / v;
                const rec = $(`recip-${j}-${i}`);
                if (rec) rec.textContent = fmt5(1 / v);
            }
        };
    });
}

function renderAhpConsistencyCard(ahpData) {
    const ok = ahpData.is_consistent;
    $('ahpLambdaVal').textContent = fmt4(ahpData.lambda_max);
    $('ahpCiVal').textContent = fmt4(ahpData.ci);
    $('ahpRiVal').textContent = Number(ahpData.ri).toFixed(2);
    $('ahpCrVal').textContent = fmt4(ahpData.cr);
    $('ahpCrVal').className = `mt-0.5 text-lg font-extrabold font-num ${ok ? 'text-[var(--accent)]' : 'text-[var(--danger)]'}`;
    $('ahpStatusMsg').textContent = ahpData.message;

    const box = $('ahpStatusBox');
    const badge = $('ahpStatusBadge');
    box.className = `rounded-xl border p-5 ${
        ok ? 'bg-[var(--accent-soft)] border-[#b8d3c9]' : 'bg-[var(--danger-soft)] border-[#e5a3a3]'
    }`;
    badge.textContent = ahpData.status;
    badge.className = `status-chip ${ok ? 'status-chip-ok' : 'status-chip-danger'}`;
    $('btnSaveAhp').disabled = !ok;
}

function renderAhpWeightsChart(details) {
    const ctx = $('chartAhpWeights');
    if (state.charts.ahp) state.charts.ahp.destroy();
    const maxPct = Math.max(...details.map((d) => d.weight_percent), 40);
    const yMax = Math.min(100, Math.ceil((maxPct + 14) / 10) * 10);

    state.charts.ahp = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: details.map((d) => `${d.code} (${d.category})`),
            datasets: [
                {
                    label: 'Bobot (%)',
                    data: details.map((d) => d.weight_percent),
                    backgroundColor: details.map((d) => (d.category === 'Cost' ? '#78350F' : '#1E5245')),
                    borderRadius: 4,
                    maxBarThickness: 44,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                barValueLabels: { enabled: true, mode: 'percent' },
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: yMax,
                    ticks: { callback: (v) => `${v}%`, font: { size: 11 }, color: '#44524C' },
                    grid: { color: '#E8E4DA' },
                },
                x: { grid: { display: false }, ticks: { font: { size: 11, weight: '600' }, color: '#161E1B' } },
            },
        },
    });
}

async function previewAhpMatrix(matrixToTest, notifyOnBad = false) {
    try {
        const res = await apiJson('/api/ahp/preview', {
            method: 'POST',
            body: JSON.stringify({ pairwise_matrix: matrixToTest }),
        });
        state.ahpDraft = res.pairwise_matrix.map((r) => [...r]);
        renderAhpTab(res);
        if (!res.is_consistent) {
            showToast(`TIDAK KONSISTEN (CR = ${fmt4(res.cr)} > 0,10). Penyimpanan diblokir.`, 'error');
        } else if (!notifyOnBad) {
            showToast(`Matriks KONSISTEN (CR = ${fmt4(res.cr)} <= 0,10). Siap disimpan.`, 'ok');
        }
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function renderAuditTab() {
    const ahp = state.ahp;
    const saw = state.saw;
    const codes = ahp.criteria_codes;

    $('auditPairwiseBody').innerHTML =
        ahp.pairwise_matrix
            .map(
                (row, i) => `
        <tr class="hover:bg-[var(--surface-canvas)]">
            <td class="px-2.5 py-2 font-bold text-[var(--ink-primary)]">${codes[i]}</td>
            ${row.map((v) => `<td class="px-2.5 py-2 text-right">${fmt5(v)}</td>`).join('')}
        </tr>`
            )
            .join('') +
        `<tr class="bg-[var(--surface-subtle)] font-bold border-t border-[var(--border-subtle)]">
            <td class="px-2.5 py-2">Jumlah Kolom</td>
            ${ahp.column_sums.map((v) => `<td class="px-2.5 py-2 text-right">${fmt5(v)}</td>`).join('')}
        </tr>`;

    $('auditNormAhpBody').innerHTML =
        ahp.normalized_matrix
            .map(
                (row, i) => `
        <tr class="hover:bg-[var(--surface-canvas)]">
            <td class="px-2 py-2 font-bold text-[var(--ink-primary)]">${codes[i]}</td>
            ${row.map((v) => `<td class="px-2 py-2 text-right">${fmt5(v)}</td>`).join('')}
            <td class="px-2 py-2 text-right font-bold text-[var(--accent)]">${fmt5(ahp.weights[i])}</td>
        </tr>`
            )
            .join('') +
        `<tr class="bg-[var(--surface-subtle)] font-bold border-t border-[var(--border-subtle)]">
            <td class="px-2 py-2">Total</td>
            ${codes.map(() => `<td class="px-2 py-2 text-right">1.00000</td>`).join('')}
            <td class="px-2 py-2 text-right text-[var(--accent)]">${fmt5(ahp.weight_sum)}</td>
        </tr>`;

    $('auditConsistencyBody').innerHTML = ahp.criteria_details
        .map(
            (c) => `
        <tr class="hover:bg-[var(--surface-canvas)]">
            <td class="px-3 py-2 font-sans font-semibold text-[var(--ink-primary)]">${esc(c.code)}: ${esc(c.name)}</td>
            <td class="px-3 py-2 text-right">${fmt5(c.weight)}</td>
            <td class="px-3 py-2 text-right">${fmt5(c.weighted_sum)}</td>
            <td class="px-3 py-2 text-right font-bold">${fmt5(c.consistency_vector)}</td>
        </tr>`
        )
        .join('');

    $('auditConsistencySummary').innerHTML = `
        <div class="flex justify-between"><span class="text-[var(--ink-secondary)]">Jumlah Kriteria (n)</span><strong>${ahp.n}</strong></div>
        <div class="flex justify-between"><span class="text-[var(--ink-secondary)]">&lambda;<sub>maks</sub> = rata-rata(CV)</span><strong>${fmt4(ahp.lambda_max)}</strong></div>
        <div class="flex justify-between"><span class="text-[var(--ink-secondary)]">CI = (&lambda;<sub>maks</sub> &minus; n)/(n &minus; 1)</span><strong>${fmt4(ahp.ci)}</strong></div>
        <div class="flex justify-between"><span class="text-[var(--ink-secondary)]">RI Saaty (n = ${ahp.n})</span><strong>${Number(ahp.ri).toFixed(2)}</strong></div>
        <div class="pt-2 border-t border-[var(--border-subtle)] flex justify-between items-center">
            <span class="font-bold text-[var(--ink-primary)]">CR = CI / RI</span>
            <strong class="${ahp.is_consistent ? 'text-[var(--accent)]' : 'text-[var(--danger)]'}">${fmt4(ahp.cr)} (${ahp.status})</strong>
        </div>`;

    $('auditExtremeBody').innerHTML = codes
        .map((code) => {
            const ex = saw.extreme_values[code];
            const fmtVal = (v) => (code === 'C1' || code === 'C5' ? fmtRp(v) : v);
            return `
            <tr class="hover:bg-[var(--surface-canvas)]">
                <td class="px-2.5 py-2 font-bold">${code}</td>
                <td class="px-2.5 py-2 font-sans text-[var(--ink-primary)]">${esc(ex.name)}</td>
                <td class="px-2.5 py-2 text-center"><span class="status-chip font-sans ${ex.category === 'Cost' ? 'status-chip-warn' : 'status-chip-ok'}">${ex.category}</span></td>
                <td class="px-2.5 py-2 text-right">${fmtVal(ex.min)}</td>
                <td class="px-2.5 py-2 text-right">${fmtVal(ex.max)}</td>
                <td class="px-2.5 py-2 text-right font-bold text-[var(--accent)]">${ex.reference_type.toUpperCase()}: ${fmtVal(ex.reference_value)}</td>
            </tr>`;
        })
        .join('');

    $('auditTop3Formulas').innerHTML = saw.rankings
        .slice(0, 3)
        .map((r) => {
            const terms = codes
                .map((c, idx) => `(${fmt5(ahp.weights[idx])} &times; ${fmt4(r.normalized_values[c])})`)
                .join(' + ');
            return `
            <div class="rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-3 text-xs">
                <div class="flex items-center justify-between gap-2 mb-1">
                    <strong class="text-[var(--ink-primary)]">#${r.rank} ${esc(r.kode)}: ${esc(r.nama_alternatif)}</strong>
                    <span class="font-num font-extrabold text-[var(--accent)]">V = ${fmt4(r.preference_score)}</span>
                </div>
                <div class="font-num text-[11px] text-[var(--ink-secondary)] leading-relaxed break-all">V<sub>${esc(r.kode)}</sub> = ${terms} = <strong class="text-[var(--ink-primary)]">${fmt4(r.preference_score)}</strong></div>
            </div>`;
        })
        .join('');

    renderAuditMatrix();
}

function renderAuditMatrix() {
    if (!state.saw) return;
    const mode = $('auditModeSelect').value;
    const q = $('auditSearch').value.trim().toLowerCase();
    const rows = state.saw.rankings.filter((r) =>
        !q ? true : r.kode.toLowerCase().includes(q) || r.nama_alternatif.toLowerCase().includes(q)
    );

    const colLabels =
        mode === 'X'
            ? ['C1 (Rp)', 'C2', 'C3 (Mbps)', 'C4', 'C5 (Rp)']
            : mode === 'W'
              ? ['w1*r1', 'w2*r2', 'w3*r3', 'w4*r4', 'w5*r5']
              : ['r C1', 'r C2', 'r C3', 'r C4', 'r C5'];

    $('auditMatrixHead').innerHTML = `<tr>
        <th scope="col" class="px-3 py-2.5 text-center">Rank</th>
        <th scope="col" class="px-3 py-2.5 text-left">Kode</th>
        <th scope="col" class="px-3 py-2.5 text-left font-sans">Nama Paket</th>
        ${colLabels.map((l) => `<th scope="col" class="px-3 py-2.5 text-right">${l}</th>`).join('')}
        <th scope="col" class="px-3 py-2.5 text-right text-[var(--accent)]">Skor V<sub>i</sub></th>
    </tr>`;

    if (rows.length === 0) {
        $('auditMatrixBody').innerHTML = emptyTableRow(
            9,
            'Tidak ada baris matriks yang cocok dengan filter paket saat ini.',
            'btnResetAuditFilter'
        );
        $('btnResetAuditFilter').onclick = () => {
            $('auditSearch').value = '';
            renderAuditMatrix();
        };
        return;
    }

    $('auditMatrixBody').innerHTML = rows
        .map((r) => {
            const vals =
                mode === 'X'
                    ? [fmtRp(r.c1_harga_bulanan), r.c2_area, `${r.c3_kecepatan}`, r.c4_tv_kabel, fmtRp(r.c5_biaya_registrasi)]
                    : mode === 'W'
                      ? ['C1', 'C2', 'C3', 'C4', 'C5'].map((c) => fmt4(r.weighted_values[c]))
                      : ['C1', 'C2', 'C3', 'C4', 'C5'].map((c) => fmt4(r.normalized_values[c]));
            return `
            <tr class="hover:bg-[var(--surface-canvas)]">
                <td class="px-3 py-2 text-center font-bold">${r.rank}</td>
                <td class="px-3 py-2 font-bold">${esc(r.kode)}</td>
                <td class="px-3 py-2 font-sans text-[var(--ink-primary)]">${esc(r.nama_alternatif)}</td>
                ${vals.map((v) => `<td class="px-3 py-2 text-right">${v}</td>`).join('')}
                <td class="px-3 py-2 text-right font-extrabold text-[var(--accent)]">${fmt4(r.preference_score)}</td>
            </tr>`;
        })
        .join('');
}

function populateSimulationSelectors() {
    const rankings = state.saw.rankings;
    const opts = rankings
        .map((r) => `<option value="${esc(r.kode)}">#${r.rank} ${esc(r.kode)}: ${esc(r.nama_alternatif)} (${fmt4(r.preference_score)})</option>`)
        .join('');

    ['whatIfTarget', 'goalTarget', 'goalRival'].forEach((id) => {
        const el = $(id);
        const prev = el.value;
        el.innerHTML = opts;
        if (rankings.some((r) => r.kode === prev)) {
            el.value = prev;
        }
    });

    if (!$('whatIfTarget').value && rankings[1]) $('whatIfTarget').value = rankings[1].kode;
    if (rankings[1]) $('goalTarget').value = rankings[1].kode;
    if (rankings[0]) $('goalRival').value = rankings[0].kode;
    syncWhatIfFields();
    syncSlidersFromWeights(state.ahp.weights);
}

function syncWhatIfFields() {
    const kode = $('whatIfTarget').value;
    const alt = state.alternatives.find((a) => a.kode === kode);
    if (!alt) return;
    $('whatIfC1').value = alt.c1_harga_bulanan;
    $('whatIfC2').value = alt.c2_area;
    $('whatIfC3').value = alt.c3_kecepatan;
    $('whatIfC4').value = alt.c4_tv_kabel;
    $('whatIfC5').value = alt.c5_biaya_registrasi;
}

function syncSlidersFromWeights(weightsArr) {
    const ids = ['sliderC1', 'sliderC2', 'sliderC3', 'sliderC4', 'sliderC5'];
    ids.forEach((id, i) => {
        const pct = Number((weightsArr[i] * 100).toFixed(1));
        $(id).value = pct;
        $(`${id}Val`).textContent = `${pct.toFixed(1)}%`;
    });
    updateSliderTotalBadge();
}

function updateSliderTotalBadge() {
    const vals = ['sliderC1', 'sliderC2', 'sliderC3', 'sliderC4', 'sliderC5'].map((id) => Number($(id).value));
    const sum = vals.reduce((a, b) => a + b, 0);
    const badge = $('sliderTotalBadge');
    badge.textContent = `Total: ${sum.toFixed(1)}%`;
    const ok = Math.abs(sum - 100) <= 0.6;
    badge.className = `status-chip font-num ${ok ? 'status-chip-ok' : 'status-chip-warn'}`;
    return vals;
}

async function loadScenariosTable() {
    try {
        const res = await apiJson('/api/analysis/scenarios');
        const order = ['baseline', 'hemat_biaya', 'wfh_gaming', 'hiburan_keluarga'];
        $('scenariosSummaryBody').innerHTML = order
            .map((key) => {
                const s = res.scenarios[key];
                const wStr = ['C1', 'C2', 'C3', 'C4', 'C5']
                    .map((c) => `${(s.scenario_weights[c] * 100).toFixed(1)}%`)
                    .join(', ');
                return `
                <tr class="hover:bg-[var(--surface-canvas)]">
                    <td class="px-3.5 py-2.5 font-semibold text-[var(--ink-primary)]">${esc(s.scenario_name)}</td>
                    <td class="px-3.5 py-2.5 font-num text-xs text-[var(--ink-secondary)]">${wStr}</td>
                    <td class="px-3.5 py-2.5 font-semibold text-[var(--accent)]">${esc(s.top_1_scenario.kode)}: ${esc(s.top_1_scenario.nama_alternatif)}</td>
                    <td class="px-3.5 py-2.5 text-right font-num font-bold">${fmt4(s.top_1_scenario.preference_score)}</td>
                    <td class="px-3.5 py-2.5 text-center">
                        <span class="status-chip ${s.rank_reversal_top1 ? 'status-chip-warn' : 'status-chip-ok'}">${s.rank_reversal_top1 ? 'Ya (Berubah)' : 'Tidak (Stabil)'}</span>
                    </td>
                    <td class="px-3.5 py-2.5 text-right font-num font-bold">${fmt4(s.spearman.rho)}</td>
                    <td class="px-3.5 py-2.5 text-[var(--ink-secondary)]">${esc(s.spearman.interpretation)}</td>
                </tr>`;
            })
            .join('');

        renderSensitivityResult(res.scenarios[state.activeScenario] || res.scenarios.baseline);
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function runSensitivity(payload) {
    try {
        const res = await apiJson('/api/analysis/sensitivity', {
            method: 'POST',
            body: JSON.stringify(payload),
        });
        renderSensitivityResult(res);
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function renderSensitivityResult(res) {
    const wArr = ['C1', 'C2', 'C3', 'C4', 'C5'].map((c) => res.scenario_weights[c]);
    syncSlidersFromWeights(wArr);

    $('sensitivityMetaBox').innerHTML = `
        <div class="flex items-center justify-between gap-2 flex-wrap mb-2">
            <strong class="text-sm text-[var(--ink-primary)]">${esc(res.scenario_name)}</strong>
            <div class="flex items-center gap-2 flex-wrap">
                <span class="status-chip ${res.rank_reversal_top1 ? 'status-chip-warn' : 'status-chip-ok'}">${res.rank_reversal_top1 ? 'RANK REVERSAL TERDETEKSI' : 'PERINGKAT #1 STABIL'}</span>
                <span class="status-chip status-chip-neutral font-num">Spearman &rho; = ${fmt4(res.spearman.rho)}</span>
            </div>
        </div>
        <p class="text-xs sm:text-sm text-[var(--ink-secondary)] leading-relaxed">${esc(res.interpretation)}</p>`;

    const top10 = res.top_10_comparison;
    const ctx = $('chartSensitivity');
    if (state.charts.sensitivity) state.charts.sensitivity.destroy();
    state.charts.sensitivity = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: top10.map((r) => `#${r.scenario_rank} ${r.kode}`),
            datasets: [
                {
                    label: 'Skor Baseline AHP',
                    data: top10.map((r) => Number(r.baseline_score.toFixed(4))),
                    backgroundColor: '#C5C0B4',
                    borderRadius: 4,
                },
                {
                    label: 'Skor Skenario Aktif',
                    data: top10.map((r) => Number(r.scenario_score.toFixed(4))),
                    backgroundColor: '#1E5245',
                    borderRadius: 4,
                },
            ],
        },
        options: {
            animation: false,
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { min: 0, max: 1, grid: { color: '#E8E4DA' }, ticks: { font: { size: 11 }, color: '#44524C' } },
                x: { grid: { display: false }, ticks: { font: { size: 11, weight: '600' }, color: '#161E1B' } },
            },
            plugins: {
                legend: { position: 'bottom', labels: { boxWidth: 12, font: { size: 11 }, color: '#161E1B' } },
            },
        },
    });
}

async function runWhatIf() {
    const target_kode = $('whatIfTarget').value;
    const changes = {
        c1_harga_bulanan: Number($('whatIfC1').value),
        c2_area: Number($('whatIfC2').value),
        c3_kecepatan: Number($('whatIfC3').value),
        c4_tv_kabel: Number($('whatIfC4').value),
        c5_biaya_registrasi: Number($('whatIfC5').value),
    };
    try {
        const res = await apiJson('/api/analysis/what-if', {
            method: 'POST',
            body: JSON.stringify({ target_kode, changes }),
        });
        const deltaSign = res.score_delta >= 0 ? '+' : '';
        const badgeText =
            res.rank_improvement > 0
                ? `Naik +${res.rank_improvement} posisi`
                : res.rank_improvement < 0
                  ? `Turun ${res.rank_improvement} posisi`
                  : 'Peringkat tetap';
        const badgeCls =
            res.rank_improvement > 0
                ? 'status-chip-ok'
                : res.rank_improvement < 0
                  ? 'status-chip-danger'
                  : 'status-chip-neutral';

        $('whatIfResultBox').innerHTML = `
            <div class="space-y-4">
                <div class="flex items-center justify-between gap-2 flex-wrap">
                    <strong class="font-editorial text-base text-[var(--ink-primary)]">${esc(res.target_kode)}: ${esc(res.nama_alternatif)}</strong>
                    <span class="status-chip ${badgeCls}">${badgeText}</span>
                </div>
                <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    <div class="rounded-lg border border-[var(--border-subtle)] p-3">
                        <div class="text-xs text-[var(--ink-secondary)]">Sebelum Simulasi</div>
                        <div class="text-xl font-extrabold font-num text-[var(--ink-primary)] mt-0.5">#${res.before.rank}</div>
                        <div class="text-xs font-num text-[var(--ink-secondary)]">V = ${fmt4(res.before.preference_score)}</div>
                    </div>
                    <div class="rounded-lg border border-[#b8d3c9] bg-[var(--accent-soft)] p-3">
                        <div class="text-xs text-[var(--accent-hover)] font-semibold">Sesudah Simulasi</div>
                        <div class="text-xl font-extrabold font-num text-[var(--accent)] mt-0.5">#${res.after.rank}</div>
                        <div class="text-xs font-num text-[var(--accent-hover)]">V = ${fmt4(res.after.preference_score)}</div>
                    </div>
                    <div class="rounded-lg border border-[var(--border-subtle)] p-3">
                        <div class="text-xs text-[var(--ink-secondary)]">Selisih Skor (&Delta;V)</div>
                        <div class="text-xl font-extrabold font-num ${res.score_delta >= 0 ? 'text-[var(--accent)]' : 'text-[var(--danger)]'} mt-0.5">${deltaSign}${fmt4(res.score_delta)}</div>
                        <div class="text-xs font-num text-[var(--ink-secondary)]">Top #1: ${esc(res.top_1_after.kode)}</div>
                    </div>
                </div>
                <div class="space-y-2.5 font-num text-xs">
                    <div>
                        <div class="flex justify-between mb-1"><span>Sebelum (#${res.before.rank})</span><strong>${fmt4(res.before.preference_score)}</strong></div>
                        <div class="h-2.5 rounded bg-[var(--surface-subtle)] overflow-hidden"><div class="h-full bg-[#8D9A94]" style="width:${Math.min(100, res.before.preference_score * 100)}%"></div></div>
                    </div>
                    <div>
                        <div class="flex justify-between mb-1"><span>Sesudah (#${res.after.rank})</span><strong class="text-[var(--accent)]">${fmt4(res.after.preference_score)}</strong></div>
                        <div class="h-2.5 rounded bg-[var(--surface-subtle)] overflow-hidden"><div class="h-full bg-[var(--accent)]" style="width:${Math.min(100, res.after.preference_score * 100)}%"></div></div>
                    </div>
                </div>
                <div class="rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-3 text-xs sm:text-sm text-[var(--ink-primary)] leading-relaxed">${esc(res.interpretation)}</div>
            </div>`;
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function runGoalSeeking() {
    const payload = {
        target_kode: $('goalTarget').value,
        rival_kode: $('goalRival').value,
        criterion_field: $('goalCriterion').value,
    };
    try {
        const res = await apiJson('/api/analysis/goal-seeking', {
            method: 'POST',
            body: JSON.stringify(payload),
        });
        const isRp = payload.criterion_field === 'c1_harga_bulanan' || payload.criterion_field === 'c5_biaya_registrasi';
        const fmtMetric = (v) =>
            v === null || v === undefined
                ? '-'
                : isRp
                  ? fmtRp(v)
                  : payload.criterion_field === 'c3_kecepatan'
                    ? `${Number(v).toFixed(1)} Mbps`
                    : `${Number(v).toFixed(1)}`;

        if (!res.feasible) {
            $('goalResultBox').innerHTML = `
                <div class="rounded-lg border border-[var(--danger)] bg-[var(--danger-soft)] p-4 space-y-2">
                    <div class="flex items-center justify-between gap-2"><strong class="text-[var(--danger)]">Target Tidak Layak (Infeasible)</strong><span class="status-chip status-chip-danger">INFEASIBLE</span></div>
                    <p class="text-xs sm:text-sm text-[var(--danger)] leading-relaxed">${esc(res.interpretation)}</p>
                </div>`;
            return;
        }

        const v = res.verification;
        $('goalResultBox').innerHTML = `
            <div class="space-y-4">
                <div class="flex items-center justify-between gap-2 flex-wrap">
                    <strong class="font-editorial text-base text-[var(--ink-primary)]">${esc(res.target_kode)} (${esc(res.target_nama)}) menuju peringkat di atas ${esc(res.rival_kode)}</strong>
                    <span class="status-chip status-chip-ok">LAYAK (FEASIBLE)</span>
                </div>
                <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    <div class="rounded-lg border border-[var(--border-subtle)] p-3">
                        <div class="text-xs text-[var(--ink-secondary)]">Nilai ${esc(res.criterion.code)} Saat Ini</div>
                        <div class="text-base font-extrabold font-num text-[var(--ink-primary)] mt-0.5">${fmtMetric(res.current_value)}</div>
                    </div>
                    <div class="rounded-lg border border-[#d9b65c] bg-[var(--warn-soft)] p-3">
                        <div class="text-xs text-[var(--warn)] font-semibold">Titik Impas (Break-Even)</div>
                        <div class="text-base font-extrabold font-num text-[var(--warn)] mt-0.5">${fmtMetric(res.breakeven_value)}</div>
                    </div>
                    <div class="rounded-lg border border-[#b8d3c9] bg-[var(--accent-soft)] p-3">
                        <div class="text-xs text-[var(--accent-hover)] font-semibold">Target Rekomendasi</div>
                        <div class="text-base font-extrabold font-num text-[var(--accent)] mt-0.5">${fmtMetric(res.recommended_value)}</div>
                        <div class="text-xs font-num text-[var(--accent-hover)]">(${res.delta_percent >= 0 ? '+' : ''}${res.delta_percent}%)</div>
                    </div>
                </div>
                ${
                    v
                        ? `<div class="rounded-lg bg-[var(--accent-soft)] border border-[#b8d3c9] p-3 font-num text-xs text-[var(--accent-hover)]">
                            <div class="font-sans font-semibold mb-0.5">Verifikasi SAW Aktual (Rust Engine):</div>
                            <strong>${esc(res.target_kode)} = Rank #${v.target_rank_after} (V = ${fmt4(v.target_score_after)}) vs ${esc(res.rival_kode)} = Rank #${v.rival_rank_after} (V = ${fmt4(v.rival_score_after)})</strong>
                        </div>`
                        : ''
                }
                <div class="rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-3 text-xs sm:text-sm text-[var(--ink-primary)] leading-relaxed">${esc(res.interpretation)}</div>
            </div>`;
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function switchTab(tab) {
    state.activeTab = tab;
    document.querySelectorAll('.tab-panel').forEach((p) => p.classList.add('hidden'));
    $(`panel-${tab}`).classList.remove('hidden');
    $('topbarTitle').textContent = TAB_TITLES[tab] || 'SPK Provider ISP';

    document.querySelectorAll('.nav-btn').forEach((btn) => {
        const active = btn.dataset.tab === tab;
        btn.setAttribute('aria-selected', String(active));
        btn.className = `nav-btn w-full min-h-11 flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition border-l-4 ${
            active
                ? 'bg-[var(--accent-rail-active)] text-white font-semibold border-[var(--accent-focus-rail)]'
                : 'text-[var(--ink-rail)] font-medium hover:bg-[#1f342e] border-transparent'
        }`;
    });

    closeMobileMenu();
    if (tab === 'dashboard' && state.saw) {
        requestAnimationFrame(() => {
            state.charts.top10?.resize();
            state.charts.radar?.resize();
        });
    }
    if (tab === 'ahp' && state.ahpPreview) {
        requestAnimationFrame(() => renderAhpWeightsChart(state.ahpPreview.criteria_details));
    }
    if (tab === 'analysis') loadScenariosTable();
}

function togglePresentationMode() {
    const active = document.body.classList.toggle('presentation-mode');
    $('presentationBanner').classList.toggle('hidden', !active);
    $('btnPresentation').setAttribute('aria-pressed', String(active));
    $('btnPresentationLabel').textContent = active ? 'Keluar Presentasi' : 'Mode Presentasi';
    if (active) {
        showToast('Mode Presentasi aktif. Ukuran huruf diperbesar dan tombol admin disembunyikan.', 'info');
    }
}

function openMobileMenu() {
    state.lastFocusedEl = document.activeElement;
    $('appSidebar').classList.remove('-translate-x-full');
    $('mobileBackdrop').classList.remove('hidden');
    $('btnMobileMenu').setAttribute('aria-expanded', 'true');
    $('tab-dashboard').focus();
}

function closeMobileMenu() {
    const wasOpen = !$('mobileBackdrop').classList.contains('hidden');
    $('appSidebar').classList.add('-translate-x-full');
    $('mobileBackdrop').classList.add('hidden');
    $('btnMobileMenu').setAttribute('aria-expanded', 'false');
    if (wasOpen && $('btnMobileMenu')) {
        $('btnMobileMenu').focus();
    }
}

document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.nav-btn').forEach((btn) => {
        btn.onclick = () => switchTab(btn.dataset.tab);
    });

    $('btnToggleSidebar').onclick = () => {
        const collapsed = document.body.classList.toggle('sidebar-collapsed');
        $('btnToggleSidebar').setAttribute('aria-expanded', String(!collapsed));
    };
    $('btnMobileMenu').onclick = () => {
        const open = $('mobileBackdrop').classList.contains('hidden');
        if (open) openMobileMenu();
        else closeMobileMenu();
    };
    $('mobileBackdrop').onclick = closeMobileMenu;
    $('btnPresentation').onclick = togglePresentationMode;
    $('btnExitPresentation').onclick = togglePresentationMode;
    $('btnRefreshAll').onclick = () => loadAllData();
    $('btnRetryLoad').onclick = () => loadAllData();
    $('btnGoToAudit').onclick = () => switchTab('audit');

    document.addEventListener('keydown', (e) => {
        if (e.key.toLowerCase() === 'p' && !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)) {
            togglePresentationMode();
        }
        if (e.key === 'Escape') {
            if (!$('altModal').classList.contains('hidden')) closeAltModal();
            if (!$('confirmModal').classList.contains('hidden')) closeConfirm(false);
            if (!$('mobileBackdrop').classList.contains('hidden')) closeMobileMenu();
        }
    });

    $('dashSearch').oninput = renderDashboardTable;
    $('dashProviderFilter').onchange = renderDashboardTable;
    $('radarSelectA').onchange = renderRadarChart;
    $('radarSelectB').onchange = renderRadarChart;

    $('dataSearch').oninput = renderAlternativesTable;
    $('dataProviderFilter').onchange = renderAlternativesTable;
    $('btnOpenAddModal').onclick = () => openAltModal('create');
    $('btnCloseAltModal').onclick = closeAltModal;
    $('btnCancelAltModal').onclick = closeAltModal;
    $('altForm').onsubmit = submitAltForm;

    $('btnTriggerImport').onclick = () => $('inputImportCsv').click();
    $('inputImportCsv').onchange = async (e) => {
        const file = e.target.files?.[0];
        if (!file) return;
        const fd = new FormData();
        fd.append('file', file);
        try {
            const res = await apiJson('/api/alternatives/import-csv', { method: 'POST', body: fd });
            showToast(res.message, 'ok');
            await loadAllData();
        } catch (err) {
            showToast(err.message, 'error');
        } finally {
            e.target.value = '';
        }
    };

    const doResetData = async () => {
        const ok = await askConfirm(
            'Reset ke 50 Data Default?',
            'Seluruh perubahan data alternatif di MySQL akan diganti kembali dengan 50 paket ISP bawaan.'
        );
        if (!ok) return;
        try {
            const res = await apiJson('/api/alternatives/reset', { method: 'POST' });
            showToast(res.message, 'ok');
            await loadAllData();
        } catch (err) {
            showToast(err.message, 'error');
        }
    };
    $('btnResetData').onclick = doResetData;
    $('btnWarningReset').onclick = doResetData;

    $('btnConfirmCancel').onclick = () => closeConfirm(false);
    $('btnConfirmOk').onclick = () => closeConfirm(true);

    $('btnPreviewAhp').onclick = () => previewAhpMatrix(state.ahpDraft, false);
    $('btnDemoInconsistent').onclick = () => previewAhpMatrix(INCONSISTENT_DEMO_MATRIX, true);
    $('btnSaveAhp').onclick = async () => {
        try {
            const res = await apiJson('/api/ahp', {
                method: 'PUT',
                body: JSON.stringify({ pairwise_matrix: state.ahpDraft }),
            });
            showToast(res.message, 'ok');
            await loadAllData();
        } catch (err) {
            showToast(err.message, 'error');
        }
    };
    $('btnResetAhp').onclick = async () => {
        try {
            const res = await apiJson('/api/ahp/reset', { method: 'POST' });
            showToast(res.message, 'ok');
            await loadAllData();
        } catch (err) {
            showToast(err.message, 'error');
        }
    };

    $('auditSearch').oninput = renderAuditMatrix;
    $('auditModeSelect').onchange = renderAuditMatrix;

    document.querySelectorAll('.scenario-btn').forEach((btn) => {
        btn.onclick = () => {
            state.activeScenario = btn.dataset.scenario;
            document.querySelectorAll('.scenario-btn').forEach((b) => {
                const act = b === btn;
                b.className = `scenario-btn text-left p-4 rounded-lg min-h-11 transition ${
                    act
                        ? 'border-2 border-[var(--accent)] bg-[var(--accent-soft)]'
                        : 'border border-[var(--border-control)] hover:border-[var(--accent)] bg-white'
                }`;
            });
            runSensitivity({ scenario_key: btn.dataset.scenario });
        };
    });

    ['sliderC1', 'sliderC2', 'sliderC3', 'sliderC4', 'sliderC5'].forEach((id) => {
        $(id).oninput = () => {
            $(`${id}Val`).textContent = `${Number($(id).value).toFixed(1)}%`;
            updateSliderTotalBadge();
        };
    });

    $('btnNormalizeSliders').onclick = () => {
        const vals = updateSliderTotalBadge();
        const sum = vals.reduce((a, b) => a + b, 0);
        if (sum <= 0) return;
        syncSlidersFromWeights(vals.map((v) => v / sum));
    };

    $('btnRunCustomSens').onclick = () => {
        const vals = updateSliderTotalBadge();
        const sum = vals.reduce((a, b) => a + b, 0);
        if (sum <= 0) {
            showToast('Total bobot slider harus lebih besar dari 0%.', 'warn');
            return;
        }
        runSensitivity({ custom_weights: vals.map((v) => v / sum) });
    };

    $('whatIfTarget').onchange = syncWhatIfFields;
    $('btnResetWhatIf').onclick = syncWhatIfFields;
    $('btnPresetPromoA31').onclick = () => {
        $('whatIfTarget').value = 'A31';
        syncWhatIfFields();
        $('whatIfC1').value = 197000;
        $('whatIfC5').value = 50000;
        showToast('Skenario Promo A31 dimuat (Harga Rp 197.000, Registrasi Rp 50.000).', 'info');
    };
    $('btnRunWhatIf').onclick = runWhatIf;
    $('btnRunGoalSeeking').onclick = runGoalSeeking;

    loadAllData();
});
