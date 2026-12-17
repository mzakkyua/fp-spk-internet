const state = {
    profile: 'seimbang',
    recommendations: [],
    compareCodes: [],
    providersLoaded: false,
    lastMeta: null,
};

const $ = (id) => document.getElementById(id);
const fmtRp = (v) => `Rp ${Math.round(Number(v)).toLocaleString('id-ID')}`;
const esc = (s) =>
    String(s ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');

function setPortalState(mode, errorMsg = '') {
    $('portalLoading').classList.toggle('hidden', mode !== 'loading');
    $('portalError').classList.toggle('hidden', mode !== 'error');
    $('portalEmpty').classList.toggle('hidden', mode !== 'empty');
    $('portalResultsWrap').classList.toggle('hidden', mode !== 'ready');
    if (mode === 'error') {
        $('portalErrorText').textContent = errorMsg;
    }
}

function selectProfile(profileKey) {
    state.profile = profileKey;
    document.querySelectorAll('.profile-opt').forEach((btn) => {
        const active = btn.dataset.profile === profileKey;
        btn.setAttribute('aria-pressed', String(active));
        btn.className = `profile-opt text-left p-3.5 rounded-lg min-h-11 transition ${
            active
                ? 'border-2 border-[var(--accent)] bg-[var(--accent-soft)]'
                : 'border border-[var(--border-control)] hover:border-[var(--accent)] bg-white'
        }`;
    });
}

function buildPayload() {
    const payload = {
        profile: state.profile,
        provider: $('filterProvider').value || 'all',
    };
    const budget = $('filterBudget').value;
    const speed = $('filterSpeed').value;
    if (budget) payload.max_budget = Number(budget);
    if (speed) payload.min_speed = Number(speed);
    if (state.profile === 'custom') {
        payload.priorities = {
            harga: Number($('prioHarga').value),
            area: Number($('prioArea').value),
            kecepatan: Number($('prioSpeed').value),
            tv: Number($('prioTv').value),
            registrasi: Number($('prioReg').value),
        };
    }
    return payload;
}

async function fetchRecommendations() {
    setPortalState('loading');
    try {
        const csrf = document.querySelector('meta[name="csrf-token"]')?.content || '';
        const res = await fetch('/api/recommend', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                Accept: 'application/json',
                'X-CSRF-TOKEN': csrf,
            },
            body: JSON.stringify(buildPayload()),
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) {
            throw new Error(data.message || `Gagal memproses rekomendasi (HTTP ${res.status}).`);
        }

        if (!state.providersLoaded && Array.isArray(data.providers)) {
            const sel = $('filterProvider');
            sel.innerHTML =
                `<option value="all">Semua Provider (${data.providers.length})</option>` +
                data.providers.map((p) => `<option value="${esc(p)}">${esc(p)}</option>`).join('');
            state.providersLoaded = true;
        }

        state.recommendations = data.recommendations || [];
        state.lastMeta = {
            profile_label: data.profile_label,
            profile_summary: data.profile_summary,
            total_evaluated: data.total_evaluated,
            total_matched: data.total_matched,
        };
        state.compareCodes = state.compareCodes.filter((code) =>
            state.recommendations.some((r) => r.kode === code)
        );

        if (state.recommendations.length === 0) {
            renderCompareDock();
            closeCompareModal();
            setPortalState('empty');
            return;
        }

        renderRecommendations();
        setPortalState('ready');
    } catch (err) {
        setPortalState('error', err.message);
    }
}

function renderRecommendations() {
    const items = state.recommendations;
    const meta = state.lastMeta;
    const top = items[0];

    $('resultHeading').textContent = `Rekomendasi Terbaik: ${meta.profile_label}`;
    $('resultSubheading').textContent = meta.profile_summary;
    $('resultCountMeta').textContent = `${meta.total_matched} paket cocok dari ${meta.total_evaluated} paket`;
    $('btnCompareTop3').classList.toggle('hidden', items.length < 2);
    $('btnCompareTop3').textContent = items.length >= 3 ? 'Bandingkan Top 3' : 'Bandingkan Top 2';

    const topSelected = state.compareCodes.includes(top.kode);
    $('topPickCard').innerHTML = `
        <div class="space-y-4">
            <div class="flex items-center justify-between gap-3 flex-wrap">
                <span class="font-num text-xs font-bold text-[var(--accent)]">01 / Pilihan Paling Cocok</span>
                <span class="status-chip status-chip-ok">Kecocokan ${top.match_percent}%</span>
            </div>
            <div>
                <h3 class="font-editorial text-2xl sm:text-3xl font-extrabold text-[var(--ink-primary)] leading-tight tracking-tight">${esc(top.nama_alternatif)}</h3>
                <p class="text-sm font-semibold text-[var(--accent)] mt-1">${esc(top.provider)}</p>
            </div>
            <p class="text-sm sm:text-base font-medium text-[var(--ink-primary)] leading-relaxed">${esc(top.headline_reason)}</p>
            <div class="rounded-lg bg-[var(--accent-soft)] border border-[#b8d3c9] p-4 space-y-2">
                <div class="text-xs font-bold text-[var(--accent-hover)]">Alasan paket ini direkomendasikan untuk Anda:</div>
                <ul class="list-disc pl-5 space-y-1.5 text-xs sm:text-sm text-[var(--ink-primary)]">
                    ${top.reasons.map((r) => `<li>${esc(r)}</li>`).join('')}
                </ul>
            </div>
            <p class="text-xs text-[var(--ink-secondary)] leading-relaxed">${esc(top.tradeoff_note)}</p>
        </div>

        <div class="space-y-4 pt-4 border-t border-[var(--border-subtle)]">
            <dl class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2.5 text-xs sm:text-sm">
                <div class="rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-2.5">
                    <dt class="text-[11px] text-[var(--ink-secondary)]">Harga Bulanan</dt>
                    <dd class="font-num font-bold text-[var(--ink-primary)] mt-0.5">${fmtRp(top.harga_bulanan)}</dd>
                </div>
                <div class="rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-2.5">
                    <dt class="text-[11px] text-[var(--ink-secondary)]">Kecepatan</dt>
                    <dd class="font-num font-bold text-[var(--ink-primary)] mt-0.5">${top.kecepatan_mbps} Mbps</dd>
                </div>
                <div class="rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-2.5">
                    <dt class="text-[11px] text-[var(--ink-secondary)]">Cakupan Area</dt>
                    <dd class="font-num font-bold text-[var(--ink-primary)] mt-0.5">${top.area_skor} / 100</dd>
                </div>
                <div class="rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-2.5">
                    <dt class="text-[11px] text-[var(--ink-secondary)]">TV Kabel</dt>
                    <dd class="font-num font-bold text-[var(--ink-primary)] mt-0.5">${top.tv_skor} / 100</dd>
                </div>
                <div class="rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-2.5">
                    <dt class="text-[11px] text-[var(--ink-secondary)]">Biaya Pasang</dt>
                    <dd class="font-num font-bold text-[var(--ink-primary)] mt-0.5">${fmtRp(top.biaya_registrasi)}</dd>
                </div>
            </dl>
            <div class="flex justify-end">
                <button type="button" data-compare="${esc(top.kode)}" aria-pressed="${topSelected}" class="${topSelected ? 'btn-primary' : 'btn-secondary'} text-xs">
                    ${topSelected ? '✓ Masuk Bandingan' : '+ Bandingkan Paket Ini'}
                </button>
            </div>
        </div>
    `;

    const runners = items.slice(1, 3);
    $('runnerUpCards').innerHTML =
        runners.length === 0
            ? `<div class="editorial-card p-5 text-sm text-[var(--ink-secondary)]">Hanya 1 paket yang memenuhi filter Anda saat ini.</div>`
            : runners
                  .map((r, i) => {
                      const sel = state.compareCodes.includes(r.kode);
                      const num = String(i + 2).padStart(2, '0');
                      return `
                      <article class="editorial-card p-4 sm:p-5 flex-1 flex flex-col justify-between gap-3">
                          <div class="space-y-2">
                              <div class="flex items-center justify-between gap-2">
                                  <span class="font-num text-xs font-bold text-[var(--ink-secondary)]">${num} / Alternatif #${r.position}</span>
                                  <span class="status-chip status-chip-neutral">Kecocokan ${r.match_percent}%</span>
                              </div>
                              <div>
                                  <h4 class="font-editorial text-lg font-bold text-[var(--ink-primary)] leading-snug">${esc(r.nama_alternatif)}</h4>
                                  <div class="text-xs font-semibold text-[var(--accent)]">${esc(r.provider)}</div>
                              </div>
                              <p class="text-xs text-[var(--ink-secondary)] leading-relaxed">${esc(r.headline_reason)}</p>
                          </div>
                          <div class="pt-3 border-t border-[var(--border-subtle)] flex items-center justify-between gap-2 flex-wrap">
                              <div class="text-xs font-num text-[var(--ink-primary)] font-semibold">
                                  ${fmtRp(r.harga_bulanan)}/bln · ${r.kecepatan_mbps} Mbps
                              </div>
                              <button type="button" data-compare="${esc(r.kode)}" aria-pressed="${sel}" class="${sel ? 'btn-primary' : 'btn-secondary'} px-3 text-xs">
                                  ${sel ? '✓ Dipilih' : '+ Bandingkan'}
                              </button>
                          </div>
                      </article>`;
                  })
                  .join('');

    $('portalTableBody').innerHTML = items
        .map((r) => {
            const sel = state.compareCodes.includes(r.kode);
            return `
            <tr class="hover:bg-[var(--surface-canvas)] transition">
                <td class="px-4 py-2.5 text-center font-num font-bold text-[var(--ink-primary)]">${r.position}</td>
                <td class="px-4 py-2.5">
                    <div class="font-semibold text-[var(--ink-primary)]">${esc(r.nama_alternatif)}</div>
                    <div class="text-xs text-[var(--ink-secondary)]">${esc(r.provider)}</div>
                </td>
                <td class="px-4 py-2.5 text-right font-num font-semibold">${fmtRp(r.harga_bulanan)}</td>
                <td class="px-4 py-2.5 text-right font-num">${r.kecepatan_mbps} Mbps</td>
                <td class="px-4 py-2.5 text-right font-num">${fmtRp(r.biaya_registrasi)}</td>
                <td class="px-4 py-2.5 text-center"><span class="status-chip ${r.position === 1 ? 'status-chip-ok' : 'status-chip-neutral'}">${r.match_percent}%</span></td>
                <td class="px-4 py-2.5 text-xs text-[var(--ink-secondary)] max-w-xs">${esc(r.headline_reason)}</td>
                <td class="px-4 py-2 text-center">
                    <button type="button" data-compare="${esc(r.kode)}" aria-pressed="${sel}" class="${sel ? 'btn-primary' : 'btn-secondary'} px-3 text-xs whitespace-nowrap">
                        ${sel ? '✓ Dipilih' : '+ Bandingkan'}
                    </button>
                </td>
            </tr>`;
        })
        .join('');

    document.querySelectorAll('[data-compare]').forEach((btn) => {
        btn.onclick = () => toggleCompare(btn.dataset.compare);
    });

    renderCompareDock();
}

function getChosenPackages() {
    return state.compareCodes
        .map((code) => state.recommendations.find((r) => r.kode === code))
        .filter(Boolean);
}

function toggleCompare(kode) {
    const idx = state.compareCodes.indexOf(kode);
    if (idx >= 0) {
        state.compareCodes.splice(idx, 1);
    } else {
        if (state.compareCodes.length >= 3) {
            state.compareCodes.shift();
        }
        state.compareCodes.push(kode);
    }
    renderRecommendations();
    if (!$('compareModal').classList.contains('hidden')) {
        if (getChosenPackages().length < 2) {
            closeCompareModal();
        } else {
            renderCompareModalBody();
        }
    }
}

function renderCompareDock() {
    const dock = $('compareDock');
    const footer = $('portalFooter');
    const chosen = getChosenPackages();

    if (chosen.length === 0) {
        dock.classList.add('hidden');
        footer.classList.remove('pb-24');
        return;
    }

    dock.classList.remove('hidden');
    footer.classList.add('pb-24');
    $('compareDockTitle').textContent = `Bandingkan (${chosen.length}/3):`;

    const chipsHtml = chosen
        .map(
            (r) => `
            <span class="inline-flex items-center gap-1.5 rounded-lg bg-[#1f342e] border border-[#3a6155] px-2.5 py-1.5 text-xs text-white">
                <span class="font-medium truncate max-w-[170px]">${esc(r.nama_alternatif)}</span>
                <button type="button" data-remove-chip="${esc(r.kode)}" aria-label="Hapus ${esc(r.nama_alternatif)} dari perbandingan" class="text-[var(--accent-focus-rail)] hover:text-white font-bold px-1">
                    &times;
                </button>
            </span>`
        )
        .join('');

    const hintHtml =
        chosen.length === 1
            ? `<span class="text-xs text-[var(--ink-rail-muted)]">Pilih 1 paket lagi untuk mulai membandingkan</span>`
            : '';

    $('compareDockChips').innerHTML = chipsHtml + hintHtml;
    document.querySelectorAll('[data-remove-chip]').forEach((btn) => {
        btn.onclick = () => toggleCompare(btn.dataset.removeChip);
    });

    const openBtn = $('btnDockOpen');
    openBtn.disabled = chosen.length < 2;
    openBtn.textContent =
        chosen.length >= 2 ? `Bandingkan Sekarang (${chosen.length})` : 'Pilih Minimal 2 Paket';
}

function openCompareModal() {
    const chosen = getChosenPackages();
    if (chosen.length < 2) return;
    renderCompareModalBody();
    $('compareDock').classList.add('hidden');
    $('compareModal').classList.remove('hidden');
    document.body.style.overflow = 'hidden';
    $('btnCloseCompareModal').focus();
}

function closeCompareModal() {
    $('compareModal').classList.add('hidden');
    document.body.style.overflow = '';
    renderCompareDock();
}

function renderCompareModalBody() {
    const chosen = getChosenPackages();
    if (chosen.length < 2) return;

    const minHarga = Math.min(...chosen.map((r) => r.harga_bulanan));
    const maxSpeed = Math.max(...chosen.map((r) => r.kecepatan_mbps));
    const maxArea = Math.max(...chosen.map((r) => r.area_skor));
    const maxTv = Math.max(...chosen.map((r) => r.tv_skor));
    const minReg = Math.min(...chosen.map((r) => r.biaya_registrasi));
    const maxMatch = Math.max(...chosen.map((r) => r.match_percent));

    const badge = (text) =>
        `<span class="inline-block mt-1 status-chip status-chip-ok text-[11px]">${text}</span>`;

    const rows = [
        ['Provider', (r) => `<span class="font-semibold text-[var(--accent)]">${esc(r.provider)}</span>`],
        [
            'Tingkat Kecocokan',
            (r) =>
                `<div class="font-num font-bold text-base text-[var(--ink-primary)]">${r.match_percent}%</div>` +
                (r.match_percent === maxMatch ? badge('Skor Tertinggi') : ''),
        ],
        [
            'Harga Bulanan',
            (r) =>
                `<div class="font-num font-bold text-[var(--ink-primary)]">${fmtRp(r.harga_bulanan)}</div>` +
                (r.harga_bulanan === minHarga ? badge('Paling Hemat') : ''),
        ],
        [
            'Kecepatan Internet',
            (r) =>
                `<div class="font-num font-bold text-[var(--ink-primary)]">${r.kecepatan_mbps} Mbps</div>` +
                (r.kecepatan_mbps === maxSpeed ? badge('Paling Kencang') : ''),
        ],
        [
            'Cakupan Area',
            (r) =>
                `<div class="font-num font-semibold">${r.area_skor} / 100</div>` +
                (r.area_skor === maxArea ? badge('Area Terluas') : ''),
        ],
        [
            'Layanan TV Kabel',
            (r) =>
                `<div class="font-num font-semibold">${r.tv_skor} / 100</div>` +
                (r.tv_skor === maxTv ? badge('TV Terlengkap') : ''),
        ],
        [
            'Biaya Pasang Awal',
            (r) =>
                `<div class="font-num font-semibold">${fmtRp(r.biaya_registrasi)}</div>` +
                (r.biaya_registrasi === minReg ? badge('Pasang Termurah') : ''),
        ],
        ['Alasan Utama', (r) => `<p class="text-xs text-[var(--ink-secondary)] leading-relaxed">${esc(r.headline_reason)}</p>`],
        ['Pertimbangan', (r) => `<p class="text-xs text-[var(--ink-secondary)] leading-relaxed">${esc(r.tradeoff_note)}</p>`],
    ];

    $('compareModalBody').innerHTML = `
        <div class="table-scroll overflow-x-auto">
            <table class="w-full text-left border-collapse text-sm min-w-[540px]">
                <thead class="bg-[var(--accent-soft)] border-b border-[var(--border-subtle)]">
                    <tr>
                        <th scope="col" class="px-4 py-3 text-xs font-bold text-[var(--ink-primary)] w-44">Aspek Perbandingan</th>
                        ${chosen
                            .map(
                                (r) => `
                            <th scope="col" class="px-4 py-3 align-top">
                                <div class="flex items-start justify-between gap-2">
                                    <div>
                                        <span class="font-num text-[11px] font-bold text-[var(--accent)]">Peringkat #${r.position}</span>
                                        <div class="font-editorial text-sm sm:text-base font-bold text-[var(--ink-primary)] leading-snug mt-0.5">${esc(r.nama_alternatif)}</div>
                                    </div>
                                    <button type="button" data-modal-remove="${esc(r.kode)}" class="text-xs text-[var(--ink-secondary)] hover:text-[var(--danger)] underline shrink-0">Hapus</button>
                                </div>
                            </th>`
                            )
                            .join('')}
                    </tr>
                </thead>
                <tbody class="divide-y divide-[var(--border-subtle)]">
                    ${rows
                        .map(
                            ([label, fn]) => `
                        <tr>
                            <th scope="row" class="px-4 py-3 text-xs font-semibold text-[var(--ink-secondary)] bg-[var(--surface-canvas)] align-top">${label}</th>
                            ${chosen.map((r) => `<td class="px-4 py-3 align-top">${fn(r)}</td>`).join('')}
                        </tr>`
                        )
                        .join('')}
                </tbody>
            </table>
        </div>`;

    document.querySelectorAll('[data-modal-remove]').forEach((btn) => {
        btn.onclick = () => toggleCompare(btn.dataset.modalRemove);
    });
}

document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.profile-opt').forEach((btn) => {
        btn.onclick = () => {
            selectProfile(btn.dataset.profile);
            fetchRecommendations();
        };
    });

    $('btnToggleCustom').onclick = () => {
        const panel = $('customPriorityPanel');
        const opening = panel.classList.toggle('hidden') === false;
        $('btnToggleCustom').setAttribute('aria-expanded', String(opening));
        $('customToggleLabel').textContent = opening ? 'Tutup' : 'Buka';
        if (opening) {
            selectProfile('custom');
        }
    };

    [
        ['prioHarga', 'prioHargaVal'],
        ['prioArea', 'prioAreaVal'],
        ['prioSpeed', 'prioSpeedVal'],
        ['prioTv', 'prioTvVal'],
        ['prioReg', 'prioRegVal'],
    ].forEach(([id, valId]) => {
        $(id).oninput = () => {
            $(valId).textContent = `${$(id).value} / 5`;
            selectProfile('custom');
        };
    });

    $('recommendForm').onsubmit = (e) => {
        e.preventDefault();
        fetchRecommendations();
    };

    ['filterBudget', 'filterSpeed', 'filterProvider'].forEach((id) => {
        $(id).onchange = fetchRecommendations;
    });

    const resetAll = () => {
        $('filterBudget').value = '';
        $('filterSpeed').value = '';
        $('filterProvider').value = 'all';
        $('customPriorityPanel').classList.add('hidden');
        $('btnToggleCustom').setAttribute('aria-expanded', 'false');
        $('customToggleLabel').textContent = 'Buka';
        selectProfile('seimbang');
        fetchRecommendations();
    };
    $('btnResetPortal').onclick = resetAll;
    $('btnClearFilters').onclick = resetAll;
    $('btnPortalRetry').onclick = fetchRecommendations;

    $('btnCompareTop3').onclick = () => {
        state.compareCodes = state.recommendations.slice(0, 3).map((r) => r.kode);
        renderRecommendations();
        openCompareModal();
    };

    const clearCompare = () => {
        state.compareCodes = [];
        closeCompareModal();
        renderRecommendations();
    };
    $('btnDockClear').onclick = clearCompare;
    $('btnModalClearCompare').onclick = clearCompare;
    $('btnDockOpen').onclick = openCompareModal;
    $('btnCloseCompareModal').onclick = closeCompareModal;
    $('btnModalDoneCompare').onclick = closeCompareModal;

    $('compareModal').onclick = (e) => {
        if (e.target === $('compareModal')) {
            closeCompareModal();
        }
    };

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && !$('compareModal').classList.contains('hidden')) {
            closeCompareModal();
        }
    });

    fetchRecommendations();
});
