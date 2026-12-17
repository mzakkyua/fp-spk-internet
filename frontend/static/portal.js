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
    btn.classList.toggle('active', active);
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

async function syncAdminNav() {
  try {
    const res = await fetch('/api/auth/me', { headers: { Accept: 'application/json' } });
    if (!res.ok) return;
    const data = await res.json();
    if (data.authenticated) {
      const headerLink = $('headerAdminLink');
      const footerLink = $('footerAdminLink');
      if (headerLink) {
        headerLink.href = '/admin';
        headerLink.textContent = 'Buka Panel Admin';
        headerLink.className = 'btn btn-primary';
      }
      if (footerLink) {
        footerLink.href = '/admin';
      }
    }
  } catch (_err) {
    // Abaikan jika gagal mengecek status sesi
  }
}

async function fetchRecommendations() {
  setPortalState('loading');
  try {
    const res = await fetch('/api/recommend', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Accept: 'application/json',
      },
      body: JSON.stringify(buildPayload()),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.detail || data.message || `Gagal memproses rekomendasi (HTTP ${res.status}).`);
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
    <div class="top-pick-top">
      <div class="card-meta-row">
        <span class="font-num" style="font-size:12px; font-weight:700; color:var(--accent);">01 / Pilihan Paling Cocok</span>
        <span class="status-chip status-chip-ok">Kecocokan ${top.match_percent}%</span>
      </div>
      <div>
        <h3 class="top-pick-name">${esc(top.nama_alternatif)}</h3>
        <p class="top-pick-provider">${esc(top.provider)}</p>
      </div>
      <p class="top-pick-headline">${esc(top.headline_reason)}</p>
      <div class="reasons-box">
        <div class="reasons-title">Alasan paket ini direkomendasikan untuk Anda:</div>
        <ul class="reasons-list">
          ${top.reasons.map((r) => `<li>${esc(r)}</li>`).join('')}
        </ul>
      </div>
      <p class="tradeoff-text">${esc(top.tradeoff_note)}</p>
    </div>

    <div class="specs-footer">
      <dl class="specs-grid">
        <div class="spec-box">
          <dt>Harga Bulanan</dt>
          <dd>${fmtRp(top.harga_bulanan)}</dd>
        </div>
        <div class="spec-box">
          <dt>Kecepatan</dt>
          <dd>${top.kecepatan_mbps} Mbps</dd>
        </div>
        <div class="spec-box">
          <dt>Cakupan Area</dt>
          <dd>${top.area_skor} / 100</dd>
        </div>
        <div class="spec-box">
          <dt>TV Kabel</dt>
          <dd>${top.tv_skor} / 100</dd>
        </div>
        <div class="spec-box">
          <dt>Biaya Pasang</dt>
          <dd>${fmtRp(top.biaya_registrasi)}</dd>
        </div>
      </dl>
      <div style="display:flex; justify-content:flex-end;">
        <button type="button" data-compare="${esc(top.kode)}" aria-pressed="${topSelected}" class="btn btn-sm ${topSelected ? 'btn-primary' : 'btn-secondary'}">
          ${topSelected ? '✓ Masuk Bandingan' : '+ Bandingkan Paket Ini'}
        </button>
      </div>
    </div>
  `;

  const runners = items.slice(1, 3);
  $('runnerUpCards').innerHTML =
    runners.length === 0
      ? `<div class="editorial-card" style="padding:20px; font-size:14px; color:var(--ink-secondary);">Hanya 1 paket yang memenuhi filter Anda saat ini.</div>`
      : runners
          .map((r, i) => {
            const sel = state.compareCodes.includes(r.kode);
            const num = String(i + 2).padStart(2, '0');
            return `
            <article class="editorial-card runner-card">
              <div style="display:flex; flex-direction:column; gap:8px;">
                <div class="card-meta-row">
                  <span class="font-num" style="font-size:12px; font-weight:700; color:var(--ink-secondary);">${num} / Alternatif #${r.position}</span>
                  <span class="status-chip status-chip-neutral">Kecocokan ${r.match_percent}%</span>
                </div>
                <div>
                  <h4 class="runner-name">${esc(r.nama_alternatif)}</h4>
                  <div style="font-size:12px; font-weight:600; color:var(--accent);">${esc(r.provider)}</div>
                </div>
                <p style="font-size:12px; color:var(--ink-secondary); line-height:1.5;">${esc(r.headline_reason)}</p>
              </div>
              <div class="runner-bottom">
                <div class="font-num" style="font-size:12px; font-weight:600;">
                  ${fmtRp(r.harga_bulanan)}/bln · ${r.kecepatan_mbps} Mbps
                </div>
                <button type="button" data-compare="${esc(r.kode)}" aria-pressed="${sel}" class="btn btn-sm ${sel ? 'btn-primary' : 'btn-secondary'}">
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
      <tr>
        <td class="text-center font-num" style="font-weight:700;">${r.position}</td>
        <td>
          <div class="pkg-name">${esc(r.nama_alternatif)}</div>
          <div class="pkg-provider">${esc(r.provider)}</div>
        </td>
        <td class="text-right font-num" style="font-weight:600;">${fmtRp(r.harga_bulanan)}</td>
        <td class="text-right font-num">${r.kecepatan_mbps} Mbps</td>
        <td class="text-right font-num">${fmtRp(r.biaya_registrasi)}</td>
        <td class="text-center"><span class="status-chip ${r.position === 1 ? 'status-chip-ok' : 'status-chip-neutral'}">${r.match_percent}%</span></td>
        <td class="reason-cell">${esc(r.headline_reason)}</td>
        <td class="text-center">
          <button type="button" data-compare="${esc(r.kode)}" aria-pressed="${sel}" class="btn btn-sm ${sel ? 'btn-primary' : 'btn-secondary'}">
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

  if (chosen.length === 0 || !$('compareModal').classList.contains('hidden')) {
    dock.classList.add('hidden');
    footer.classList.toggle('with-dock', chosen.length > 0);
    return;
  }

  dock.classList.remove('hidden');
  footer.classList.add('with-dock');
  $('compareDockTitle').textContent = `Bandingkan (${chosen.length}/3):`;

  const chipsHtml = chosen
    .map(
      (r) => `
      <span class="dock-chip">
        <span class="dock-chip-name">${esc(r.nama_alternatif)}</span>
        <button type="button" data-remove-chip="${esc(r.kode)}" aria-label="Hapus ${esc(r.nama_alternatif)} dari perbandingan" class="dock-chip-remove">
          &times;
        </button>
      </span>`
    )
    .join('');

  const hintHtml =
    chosen.length === 1
      ? `<span class="dock-hint">Pilih 1 paket lagi untuk mulai membandingkan</span>`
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

  const badge = (text) => `<span class="status-chip status-chip-ok winner-badge">${text}</span>`;

  const rows = [
    ['Provider', (r) => `<span style="font-weight:600; color:var(--accent);">${esc(r.provider)}</span>`],
    [
      'Tingkat Kecocokan',
      (r) =>
        `<div class="font-num" style="font-weight:700; font-size:16px;">${r.match_percent}%</div>` +
        (r.match_percent === maxMatch ? badge('Skor Tertinggi') : ''),
    ],
    [
      'Harga Bulanan',
      (r) =>
        `<div class="font-num" style="font-weight:700;">${fmtRp(r.harga_bulanan)}</div>` +
        (r.harga_bulanan === minHarga ? badge('Paling Hemat') : ''),
    ],
    [
      'Kecepatan Internet',
      (r) =>
        `<div class="font-num" style="font-weight:700;">${r.kecepatan_mbps} Mbps</div>` +
        (r.kecepatan_mbps === maxSpeed ? badge('Paling Kencang') : ''),
    ],
    [
      'Cakupan Area',
      (r) =>
        `<div class="font-num" style="font-weight:600;">${r.area_skor} / 100</div>` +
        (r.area_skor === maxArea ? badge('Area Terluas') : ''),
    ],
    [
      'Layanan TV Kabel',
      (r) =>
        `<div class="font-num" style="font-weight:600;">${r.tv_skor} / 100</div>` +
        (r.tv_skor === maxTv ? badge('TV Terlengkap') : ''),
    ],
    [
      'Biaya Pasang Awal',
      (r) =>
        `<div class="font-num" style="font-weight:600;">${fmtRp(r.biaya_registrasi)}</div>` +
        (r.biaya_registrasi === minReg ? badge('Pasang Termurah') : ''),
    ],
    ['Alasan Utama', (r) => `<p style="font-size:12px; color:var(--ink-secondary); line-height:1.5;">${esc(r.headline_reason)}</p>`],
    ['Pertimbangan', (r) => `<p style="font-size:12px; color:var(--ink-secondary); line-height:1.5;">${esc(r.tradeoff_note)}</p>`],
  ];

  $('compareModalBody').innerHTML = `
    <div style="overflow-x:auto;">
      <table class="compare-table">
        <thead>
          <tr>
            <th scope="col" class="compare-row-label" style="background:transparent;">Aspek Perbandingan</th>
            ${chosen
              .map(
                (r) => `
              <th scope="col">
                <div class="compare-col-head">
                  <div>
                    <span class="font-num" style="font-size:11px; font-weight:700; color:var(--accent);">Peringkat #${r.position}</span>
                    <div class="font-editorial" style="font-size:15px; font-weight:700; margin-top:2px;">${esc(r.nama_alternatif)}</div>
                  </div>
                  <button type="button" data-modal-remove="${esc(r.kode)}" class="compare-remove-link">Hapus</button>
                </div>
              </th>`
              )
              .join('')}
          </tr>
        </thead>
        <tbody>
          ${rows
            .map(
              ([label, fn]) => `
            <tr>
              <th scope="row" class="compare-row-label">${label}</th>
              ${chosen.map((r) => `<td>${fn(r)}</td>`).join('')}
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
  syncAdminNav();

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
