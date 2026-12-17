<!DOCTYPE html>
<html lang="id" class="h-full">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="csrf-token" content="{{ csrf_token() }}" />
    <title>SPK Pemilihan Provider Internet Rumah | Laravel, Rust, dan MySQL</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
    @vite(['resources/css/app.css', 'resources/js/app.js'])
</head>
<body class="min-h-full bg-[var(--surface-canvas)] text-[var(--ink-primary)] antialiased">
    <a href="#mainContent" class="skip-link">Lewati ke konten utama</a>

    <div id="toastStack" class="fixed bottom-4 right-4 z-50 flex flex-col gap-2 max-w-sm w-[calc(100vw-2rem)] pointer-events-none" aria-live="polite" aria-atomic="true"></div>

    <div id="mobileBackdrop" class="fixed inset-0 z-30 bg-[#14231F]/60 hidden lg:hidden" aria-hidden="true"></div>

    <div class="flex min-h-screen">
        <aside id="appSidebar" aria-label="Navigasi utama aplikasi" class="fixed inset-y-0 left-0 z-40 w-64 -translate-x-full lg:translate-x-0 lg:sticky lg:top-0 lg:h-screen flex flex-col bg-[var(--surface-rail)] text-[var(--ink-rail)] border-r border-[#243832] transition-transform duration-150 shrink-0">
            <div class="p-4 border-b border-[#243832]">
                <div class="sidebar-brand-inner flex items-center justify-between gap-2">
                    <div class="flex items-center gap-3 min-w-0">
                        <div class="w-10 h-10 rounded-lg bg-[var(--accent)] border border-[#3a7c6b] flex items-center justify-center text-white font-num text-xs font-bold tracking-tight shrink-0" aria-hidden="true">
                            SPK
                        </div>
                        <div class="sidebar-brand-text min-w-0">
                            <div class="font-editorial text-sm font-bold text-white leading-tight truncate">SPK Provider ISP</div>
                            <div class="text-xs text-[var(--ink-rail-muted)] truncate">Topik 12: AHP + SAW</div>
                        </div>
                    </div>
                    <button id="btnToggleSidebar" type="button" aria-label="Ciutkan atau lebarkan bilah navigasi" aria-expanded="true" title="Ciutkan atau lebarkan sidebar" class="hidden lg:inline-flex items-center justify-center w-11 h-11 rounded-lg text-[var(--ink-rail-muted)] hover:text-white hover:bg-[#1f342e] transition shrink-0">
                        <svg class="w-5 h-5" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                            <rect x="3" y="4" width="18" height="16" rx="2" />
                            <line x1="9" y1="4" x2="9" y2="20" />
                        </svg>
                    </button>
                </div>
            </div>

            <nav class="flex-1 overflow-y-auto p-3 space-y-5" role="tablist" aria-label="Modul sistem pendukung keputusan">
                <div>
                    <div class="sidebar-group-title px-3 mb-1.5 text-xs font-semibold text-[var(--ink-rail-muted)]">Ringkasan Keputusan</div>
                    <button id="tab-dashboard" data-tab="dashboard" type="button" role="tab" aria-selected="true" aria-label="Dashboard dan Ranking" title="Dashboard dan Ranking" class="nav-btn w-full min-h-11 flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold transition bg-[var(--accent-rail-active)] text-white border-l-4 border-[var(--accent-focus-rail)]">
                        <svg class="w-4 h-4 shrink-0" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/></svg>
                        <span class="sidebar-label truncate">Dashboard &amp; Ranking</span>
                    </button>
                </div>

                <div>
                    <div class="sidebar-group-title px-3 mb-1.5 text-xs font-semibold text-[var(--ink-rail-muted)]">Subsistem Data (MySQL)</div>
                    <button id="tab-data" data-tab="data" type="button" role="tab" aria-selected="false" aria-label="Data Alternatif" title="Data Alternatif" class="nav-btn w-full min-h-11 flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-[var(--ink-rail)] hover:bg-[#1f342e] border-l-4 border-transparent transition">
                        <svg class="w-4 h-4 shrink-0" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4.03 3 9 3s9-1.34 9-3V5"/><path d="M3 12c0 1.66 4.03 3 9 3s9-1.34 9-3"/></svg>
                        <span class="sidebar-label truncate">Data Alternatif</span>
                    </button>
                </div>

                <div class="space-y-1">
                    <div class="sidebar-group-title px-3 mb-1.5 text-xs font-semibold text-[var(--ink-rail-muted)]">Subsistem Model (Rust)</div>
                    <button id="tab-ahp" data-tab="ahp" type="button" role="tab" aria-selected="false" aria-label="Kriteria dan Bobot AHP" title="Kriteria dan Bobot AHP" class="nav-btn w-full min-h-11 flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-[var(--ink-rail)] hover:bg-[#1f342e] border-l-4 border-transparent transition">
                        <svg class="w-4 h-4 shrink-0" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><line x1="12" y1="3" x2="12" y2="21"/><path d="M5 7h14"/><path d="m3 14 2-7 2 7a2 2 0 0 1-4 0Z"/><path d="m17 14 2-7 2 7a2 2 0 0 1-4 0Z"/></svg>
                        <span class="sidebar-label truncate">Kriteria &amp; Bobot AHP</span>
                    </button>
                    <button id="tab-audit" data-tab="audit" type="button" role="tab" aria-selected="false" aria-label="Audit Hitung Manual" title="Audit Hitung Manual" class="nav-btn w-full min-h-11 flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-[var(--ink-rail)] hover:bg-[#1f342e] border-l-4 border-transparent transition">
                        <svg class="w-4 h-4 shrink-0" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="16" y2="17"/></svg>
                        <span class="sidebar-label truncate">Audit Hitung Manual</span>
                    </button>
                </div>

                <div>
                    <div class="sidebar-group-title px-3 mb-1.5 text-xs font-semibold text-[var(--ink-rail-muted)]">Evaluasi Keputusan</div>
                    <button id="tab-analysis" data-tab="analysis" type="button" role="tab" aria-selected="false" aria-label="Simulasi dan Sensitivitas" title="Simulasi dan Sensitivitas" class="nav-btn w-full min-h-11 flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-[var(--ink-rail)] hover:bg-[#1f342e] border-l-4 border-transparent transition">
                        <svg class="w-4 h-4 shrink-0" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/></svg>
                        <span class="sidebar-label truncate">Simulasi &amp; Sensitivitas</span>
                    </button>
                </div>
            </nav>

            <div class="sidebar-footer p-4 border-t border-[#243832] flex items-center gap-2 text-xs text-[var(--ink-rail-muted)]">
                <span class="font-num font-semibold text-[var(--accent-focus-rail)]" aria-hidden="true">f64</span>
                <span class="sidebar-footer-text truncate">Aset lokal offline, Rust Engine</span>
            </div>
        </aside>

        <div class="flex-1 flex flex-col min-w-0">
            <header class="lg:sticky lg:top-0 z-20 bg-[var(--surface-card)] border-b border-[var(--border-subtle)] px-4 sm:px-6 lg:px-8 py-3">
                <div class="flex items-center justify-between gap-3 flex-wrap">
                    <div class="flex items-center gap-3 min-w-0">
                        <button id="btnMobileMenu" type="button" aria-label="Buka menu navigasi" aria-expanded="false" aria-controls="appSidebar" class="lg:hidden btn-secondary px-3">
                            <svg class="w-5 h-5" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
                            <span>Menu</span>
                        </button>
                        <div class="min-w-0">
                            <h1 id="topbarTitle" class="text-lg sm:text-xl font-bold tracking-tight text-[var(--ink-primary)] truncate">Dashboard &amp; Rekomendasi ISP</h1>
                            <p class="text-xs text-[var(--ink-secondary)] hidden sm:block">Acuan kriteria: Siregar &amp; Wulandari (2021), pembobotan AHP dan perankingan SAW.</p>
                        </div>
                    </div>

                    <div class="flex items-center gap-2.5 flex-wrap">
                        <a href="{{ route('user.portal') }}" class="btn-secondary">Portal User</a>
                        <button id="btnPresentation" type="button" aria-pressed="false" title="Aktifkan Mode Presentasi proyektor (tombol P)" class="btn-secondary">
                            <svg class="w-4 h-4" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>
                            <span id="btnPresentationLabel">Mode Presentasi</span>
                        </button>
                        <button id="btnRefreshAll" type="button" class="admin-only btn-secondary">
                            Muat Ulang
                        </button>
                        <form method="POST" action="{{ route('admin.logout') }}" class="admin-only">
                            @csrf
                            <button type="submit" class="btn-danger">Keluar</button>
                        </form>
                    </div>
                </div>

                <div class="mt-2.5 pt-2.5 border-t border-[var(--border-subtle)] flex items-center gap-x-5 gap-y-1.5 flex-wrap text-xs text-[var(--ink-secondary)]" aria-label="Ringkasan status mesin SPK">
                    <div class="flex items-center gap-1.5">
                        <span>Dataset:</span>
                        <strong id="metaAltCount" class="font-num text-[var(--ink-primary)]">Memuat...</strong>
                    </div>
                    <div class="flex items-center gap-1.5">
                        <span>Konsistensi AHP:</span>
                        <strong id="metaCrStatus" class="font-num text-[var(--accent)]">-</strong>
                    </div>
                    <div class="flex items-center gap-1.5">
                        <span>Peringkat 1:</span>
                        <strong id="metaTop1" class="font-num text-[var(--ink-primary)]">-</strong>
                    </div>
                    <div class="flex items-center gap-1.5">
                        <span>Eksekusi Rust:</span>
                        <strong id="metaRustSpeed" class="font-num text-[var(--ink-primary)]">- ms</strong>
                    </div>
                </div>
            </header>

            <div id="presentationBanner" class="hidden bg-[var(--surface-rail)] text-[var(--ink-rail)] px-4 sm:px-6 lg:px-8 py-2.5 text-sm flex items-center justify-between gap-3 flex-wrap">
                <span><strong>Mode Presentasi Aktif:</strong> Ukuran huruf diperbesar untuk proyektor dan tombol administratif disembunyikan. Tekan <kbd class="px-1.5 py-0.5 rounded bg-[#243832] font-num text-xs">P</kbd> untuk keluar.</span>
                <button id="btnExitPresentation" type="button" class="min-h-11 px-4 rounded-lg border border-[#8AD1BC] text-white font-semibold hover:bg-[#1f342e]">Keluar Presentasi</button>
            </div>

            <div id="warningBanner" role="alert" class="hidden bg-[var(--warn-soft)] border-b border-[#d9b65c] text-[var(--warn)] px-4 sm:px-6 lg:px-8 py-3 text-sm flex items-center justify-between gap-3 flex-wrap">
                <div><strong>Peringatan Batas Data:</strong> <span id="warningBannerText"></span></div>
                <button id="btnWarningReset" type="button" class="admin-only btn-secondary">Reset 50 Data Default</button>
            </div>

            <main id="mainContent" tabindex="-1" class="flex-1 px-4 sm:px-6 lg:px-8 py-6 max-w-[1520px] w-full mx-auto space-y-6">
                <div id="loadingBanner" role="status" aria-live="polite" class="hidden editorial-card p-4 flex items-center gap-3 text-sm text-[var(--ink-secondary)]">
                    <span class="inline-block w-4 h-4 rounded-full border-2 border-[var(--accent)] border-t-transparent animate-spin" aria-hidden="true"></span>
                    <span id="loadingBannerText">Memuat data paket ISP dan menghitung AHP serta SAW melalui Rust Engine...</span>
                </div>

                <div id="errorBanner" role="alert" class="hidden rounded-xl border border-[var(--danger)] bg-[var(--danger-soft)] p-5 flex items-start justify-between gap-4 flex-wrap">
                    <div class="space-y-1">
                        <h2 class="text-base font-bold text-[var(--danger)]">Gagal memuat data dari server</h2>
                        <p id="errorBannerText" class="text-sm text-[var(--danger)]"></p>
                    </div>
                    <button id="btnRetryLoad" type="button" class="btn-danger-solid">Coba Muat Ulang</button>
                </div>

                <section id="panel-dashboard" class="tab-panel space-y-7" role="tabpanel" aria-labelledby="tab-dashboard">
                    <div class="grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch">
                        <article id="verdictHeroCard" class="lg:col-span-7 editorial-card border-t-4 border-t-[var(--accent)] p-5 sm:p-6 flex flex-col justify-between gap-5">
                            <div class="space-y-3">
                                <div class="flex items-center justify-between gap-3 flex-wrap">
                                    <span class="font-num text-xs font-bold text-[var(--accent)]">01 / Rekomendasi Utama Baseline AHP</span>
                                    <span id="heroKodeBadge" class="status-chip status-chip-ok font-num">-</span>
                                </div>
                                <div class="flex items-start justify-between gap-4 flex-wrap">
                                    <div>
                                        <h2 id="heroTop1Name" class="text-2xl sm:text-3xl font-bold text-[var(--ink-primary)] leading-tight">Memuat rekomendasi...</h2>
                                        <p id="heroTop1Provider" class="mt-1 text-sm font-semibold text-[var(--accent)]">-</p>
                                    </div>
                                    <div class="text-left sm:text-right">
                                        <div class="text-xs font-medium text-[var(--ink-secondary)]">Skor Preferensi SAW (V<sub>1</sub>)</div>
                                        <div id="heroTop1Score" class="verdict-score font-num text-3xl sm:text-4xl font-extrabold text-[var(--accent)] leading-none mt-1">-</div>
                                        <div id="heroTop1Gap" class="text-xs font-num text-[var(--ink-secondary)] mt-1.5">-</div>
                                    </div>
                                </div>
                            </div>

                            <dl id="heroSpecGrid" class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3 pt-4 border-t border-[var(--border-subtle)] text-sm"></dl>

                            <div class="pt-3 border-t border-[var(--border-subtle)] flex items-center justify-between gap-3 flex-wrap text-xs text-[var(--ink-secondary)]">
                                <span id="heroModelFootnote">Menunggu hasil evaluasi 50 alternatif.</span>
                                <button id="btnGoToAudit" type="button" class="font-semibold text-[var(--accent)] underline underline-offset-4 hover:text-[var(--accent-hover)] min-h-11 inline-flex items-center">
                                    Lihat rincian hitung manual
                                </button>
                            </div>
                        </article>

                        <div class="lg:col-span-5 flex flex-col gap-4">
                            <div class="flex items-baseline justify-between gap-2">
                                <h2 class="text-lg font-bold text-[var(--ink-primary)]">Penantang Terdekat (#2 &amp; #3)</h2>
                                <span class="text-xs text-[var(--ink-secondary)]">Selisih skor terhadap #1</span>
                            </div>
                            <div id="challengersStack" class="flex-1 flex flex-col gap-4"></div>
                        </div>
                    </div>

                    <div class="grid grid-cols-1 xl:grid-cols-12 gap-5">
                        <div class="xl:col-span-7 editorial-card p-5">
                            <div class="mb-4">
                                <h2 class="text-base font-bold text-[var(--ink-primary)]">Paket mana yang memperoleh skor preferensi SAW tertinggi? (Top 10)</h2>
                                <p class="text-xs text-[var(--ink-secondary)] mt-0.5">Nilai V<sub>i</sub> = &Sigma;(w<sub>j</sub> &middot; r<sub>ij</sub>) dari 50 paket pada bobot AHP aktif.</p>
                            </div>
                            <div class="h-[340px] relative">
                                <canvas id="chartTop10" role="img" aria-label="Grafik batang skor preferensi SAW sepuluh paket ISP teratas"></canvas>
                            </div>
                        </div>

                        <div class="xl:col-span-5 editorial-card p-5 flex flex-col">
                            <div class="mb-3">
                                <h2 class="text-base font-bold text-[var(--ink-primary)]">Di kriteria mana dua paket pilihan saling mengungguli?</h2>
                                <p class="text-xs text-[var(--ink-secondary)] mt-0.5">Skor ternormalisasi r<sub>ij</sub> skala 0 sampai 1 (garis solid dibanding garis putus-putus).</p>
                            </div>
                            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-3">
                                <div>
                                    <label for="radarSelectA" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">Paket A (garis solid)</label>
                                    <select id="radarSelectA" class="control-input w-full text-xs"></select>
                                </div>
                                <div>
                                    <label for="radarSelectB" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">Paket B (garis putus-putus)</label>
                                    <select id="radarSelectB" class="control-input w-full text-xs"></select>
                                </div>
                            </div>
                            <div class="flex-1 min-h-[280px] relative">
                                <canvas id="chartRadar" role="img" aria-label="Grafik radar perbandingan lima kriteria antara dua paket ISP"></canvas>
                            </div>
                        </div>
                    </div>

                    <div class="editorial-card overflow-hidden">
                        <div class="p-5 border-b border-[var(--border-subtle)] flex items-end justify-between gap-4 flex-wrap">
                            <div>
                                <h2 class="text-base font-bold text-[var(--ink-primary)]">Daftar Peringkat Lengkap SAW</h2>
                                <p id="dashTableMeta" class="text-xs text-[var(--ink-secondary)] mt-0.5">Memuat daftar alternatif...</p>
                            </div>
                            <div class="flex items-end gap-3 flex-wrap w-full sm:w-auto">
                                <div class="flex-1 sm:flex-initial min-w-[200px]">
                                    <label for="dashSearch" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">Cari paket atau kode</label>
                                    <input id="dashSearch" type="search" placeholder="Contoh: A50, Biznet, 100 Mbps" class="control-input w-full sm:w-60" />
                                </div>
                                <div class="min-w-[170px]">
                                    <label for="dashProviderFilter" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">Saring provider</label>
                                    <select id="dashProviderFilter" class="control-input w-full">
                                        <option value="all">Semua Provider</option>
                                    </select>
                                </div>
                            </div>
                        </div>
                        <div class="table-scroll overflow-x-auto max-h-[520px]">
                            <table class="data-table w-full text-left border-collapse text-sm">
                                <thead class="sticky top-0 bg-[var(--accent-soft)] text-[var(--ink-primary)] border-b border-[var(--border-subtle)] z-10 text-xs">
                                    <tr>
                                        <th scope="col" class="px-4 py-3 font-bold text-center w-16">Rank</th>
                                        <th scope="col" class="px-4 py-3 font-bold">Kode</th>
                                        <th scope="col" class="px-4 py-3 font-bold">Nama Paket Alternatif</th>
                                        <th scope="col" class="px-4 py-3 font-bold">Provider</th>
                                        <th scope="col" class="px-4 py-3 font-bold text-right">C1 Harga/Bln</th>
                                        <th scope="col" class="px-4 py-3 font-bold text-right">C2 Area</th>
                                        <th scope="col" class="px-4 py-3 font-bold text-right">C3 Speed</th>
                                        <th scope="col" class="px-4 py-3 font-bold text-right">C4 TV</th>
                                        <th scope="col" class="px-4 py-3 font-bold text-right">C5 Registrasi</th>
                                        <th scope="col" class="px-4 py-3 font-bold text-right">Skor V<sub>i</sub></th>
                                    </tr>
                                </thead>
                                <tbody id="dashRankingBody" class="divide-y divide-[var(--border-subtle)] text-xs sm:text-sm"></tbody>
                            </table>
                        </div>
                    </div>
                </section>

                <section id="panel-data" class="tab-panel hidden space-y-5" role="tabpanel" aria-labelledby="tab-data">
                    <div class="editorial-card p-5 space-y-4">
                        <div class="flex items-start justify-between gap-4 flex-wrap">
                            <div>
                                <h2 class="text-lg font-bold text-[var(--ink-primary)]">Subsistem Manajemen Data: Paket ISP (MySQL 8)</h2>
                                <p class="text-xs sm:text-sm text-[var(--ink-secondary)] mt-1">Data disimpan pada tabel <code class="font-num bg-[var(--surface-subtle)] px-1.5 py-0.5 rounded">spk_isp_v2.alternatives</code> dengan validasi numerik Rust dan proteksi formula CSV.</p>
                            </div>
                            <div class="flex items-center gap-2.5 flex-wrap">
                                <button id="btnOpenAddModal" type="button" class="btn-primary">+ Tambah Paket</button>
                                <input id="inputImportCsv" type="file" accept=".csv,text/csv" class="hidden" />
                                <button id="btnTriggerImport" type="button" class="admin-only btn-secondary">Import CSV</button>
                                <a href="/api/alternatives/export-csv" class="btn-secondary">Export CSV</a>
                                <button id="btnResetData" type="button" class="admin-only btn-secondary">Reset 50 Data Default</button>
                            </div>
                        </div>

                        <div class="pt-4 border-t border-[var(--border-subtle)] flex items-end justify-between gap-3 flex-wrap">
                            <div class="flex items-end gap-3 flex-wrap w-full sm:w-auto">
                                <div class="flex-1 sm:flex-initial min-w-[200px]">
                                    <label for="dataSearch" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">Cari paket</label>
                                    <input id="dataSearch" type="search" placeholder="Kode, nama paket, atau provider" class="control-input w-full sm:w-64" />
                                </div>
                                <div class="min-w-[170px]">
                                    <label for="dataProviderFilter" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">Filter provider</label>
                                    <select id="dataProviderFilter" class="control-input w-full">
                                        <option value="all">Semua Provider</option>
                                    </select>
                                </div>
                            </div>
                            <div id="dataCountLabel" class="text-xs sm:text-sm font-semibold text-[var(--ink-primary)]">Memuat data alternatif...</div>
                        </div>
                    </div>

                    <div class="editorial-card overflow-hidden">
                        <div class="table-scroll overflow-x-auto max-h-[580px]">
                            <table class="data-table w-full text-left border-collapse text-sm">
                                <thead class="sticky top-0 bg-[var(--accent-soft)] text-[var(--ink-primary)] border-b border-[var(--border-subtle)] z-10 text-xs">
                                    <tr>
                                        <th scope="col" class="px-4 py-3 font-bold">Kode</th>
                                        <th scope="col" class="px-4 py-3 font-bold">Nama Alternatif</th>
                                        <th scope="col" class="px-4 py-3 font-bold">Provider</th>
                                        <th scope="col" class="px-4 py-3 font-bold text-right">C1 Harga/Bln (Cost)</th>
                                        <th scope="col" class="px-4 py-3 font-bold text-right">C2 Area (Benefit)</th>
                                        <th scope="col" class="px-4 py-3 font-bold text-right">C3 Speed (Benefit)</th>
                                        <th scope="col" class="px-4 py-3 font-bold text-right">C4 TV (Benefit)</th>
                                        <th scope="col" class="px-4 py-3 font-bold text-right">C5 Registrasi (Cost)</th>
                                        <th scope="col" class="px-4 py-3 font-bold text-center admin-only">Aksi</th>
                                    </tr>
                                </thead>
                                <tbody id="dataAlternativesBody" class="divide-y divide-[var(--border-subtle)] text-xs sm:text-sm"></tbody>
                            </table>
                        </div>
                    </div>
                </section>

                <section id="panel-ahp" class="tab-panel hidden space-y-6" role="tabpanel" aria-labelledby="tab-ahp">
                    <div class="editorial-card p-5">
                        <div class="flex items-start justify-between gap-3 mb-4 flex-wrap">
                            <div>
                                <h2 class="text-lg font-bold text-[var(--ink-primary)]">Kriteria Penilaian &amp; Bobot Prioritas AHP</h2>
                                <p class="text-xs sm:text-sm text-[var(--ink-secondary)] mt-0.5">Referensi: <strong>Siregar &amp; Wulandari (2021)</strong>, <em>Jurnal Ilmu Komputer dan Informatika</em>, Vol. 2 No. 2, hal. 177-186.</p>
                            </div>
                            <button id="btnResetAhp" type="button" class="btn-secondary">Reset Default Jurnal (2021)</button>
                        </div>
                        <div class="table-scroll overflow-x-auto">
                            <table class="data-table w-full text-left border-collapse text-sm">
                                <thead class="bg-[var(--accent-soft)] text-[var(--ink-primary)] border-b border-[var(--border-subtle)] text-xs">
                                    <tr>
                                        <th scope="col" class="px-4 py-2.5 font-bold">Kode</th>
                                        <th scope="col" class="px-4 py-2.5 font-bold">Nama Kriteria</th>
                                        <th scope="col" class="px-4 py-2.5 font-bold text-center">Kategori</th>
                                        <th scope="col" class="px-4 py-2.5 font-bold">Satuan / Skala</th>
                                        <th scope="col" class="px-4 py-2.5 font-bold text-right">Bobot Prioritas (w)</th>
                                        <th scope="col" class="px-4 py-2.5 font-bold text-right">Persentase</th>
                                    </tr>
                                </thead>
                                <tbody id="ahpCriteriaBody" class="divide-y divide-[var(--border-subtle)] text-xs sm:text-sm"></tbody>
                            </table>
                        </div>
                    </div>

                    <div class="grid grid-cols-1 xl:grid-cols-12 gap-5">
                        <div class="xl:col-span-7 editorial-card p-5 flex flex-col gap-4">
                            <div>
                                <h2 class="text-base font-bold text-[var(--ink-primary)]">Matriks Perbandingan Berpasangan 5&times;5 (Skala Saaty 1-9)</h2>
                                <p class="text-xs text-[var(--ink-secondary)] mt-0.5">Ubah sel segitiga atas (rentang <code class="font-num">0.11111</code> hingga <code class="font-num">9</code>). Segitiga bawah otomatis dihitung kebalikan <code class="font-num">1 / a_ij</code>.</p>
                            </div>
                            <div class="table-scroll overflow-x-auto">
                                <table class="w-full text-xs border-collapse">
                                    <thead>
                                        <tr class="bg-[var(--accent-soft)] border-b border-[var(--border-subtle)] text-[var(--ink-primary)]">
                                            <th scope="col" class="px-3 py-2.5 text-left font-bold">Kriteria</th>
                                            <th scope="col" class="px-2 py-2.5 text-center font-bold">C1<br><span class="text-[11px] font-normal text-[var(--ink-secondary)]">Harga</span></th>
                                            <th scope="col" class="px-2 py-2.5 text-center font-bold">C2<br><span class="text-[11px] font-normal text-[var(--ink-secondary)]">Area</span></th>
                                            <th scope="col" class="px-2 py-2.5 text-center font-bold">C3<br><span class="text-[11px] font-normal text-[var(--ink-secondary)]">Speed</span></th>
                                            <th scope="col" class="px-2 py-2.5 text-center font-bold">C4<br><span class="text-[11px] font-normal text-[var(--ink-secondary)]">TV</span></th>
                                            <th scope="col" class="px-2 py-2.5 text-center font-bold">C5<br><span class="text-[11px] font-normal text-[var(--ink-secondary)]">Reg</span></th>
                                        </tr>
                                    </thead>
                                    <tbody id="ahpMatrixBody" class="divide-y divide-[var(--border-subtle)]"></tbody>
                                </table>
                            </div>
                            <div class="flex items-center gap-2.5 flex-wrap">
                                <button id="btnPreviewAhp" type="button" class="btn-secondary">Hitung &amp; Uji Konsistensi</button>
                                <button id="btnSaveAhp" type="button" class="btn-primary">Simpan Bobot AHP</button>
                                <button id="btnDemoInconsistent" type="button" class="btn-danger">Uji Matriks Tidak Konsisten</button>
                            </div>
                            <div class="rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-3 text-xs text-[var(--ink-secondary)] leading-relaxed">
                                <strong class="text-[var(--ink-primary)]">Skala Saaty 1-9:</strong>
                                <code class="font-num">1</code> sama penting, <code class="font-num">3</code> sedikit lebih penting, <code class="font-num">5</code> lebih penting, <code class="font-num">7</code> sangat lebih penting, <code class="font-num">9</code> mutlak, dan <code class="font-num">2, 4, 6, 8</code> nilai antara.
                            </div>
                        </div>

                        <div class="xl:col-span-5 flex flex-col gap-5">
                            <div id="ahpStatusBox" class="rounded-xl border p-5 bg-[var(--accent-soft)] border-[#b8d3c9]">
                                <div class="flex items-center justify-between gap-2 mb-3">
                                    <h2 class="text-base font-bold text-[var(--ink-primary)]">Hasil Uji Konsistensi AHP</h2>
                                    <span id="ahpStatusBadge" class="status-chip status-chip-ok">KONSISTEN</span>
                                </div>
                                <div class="grid grid-cols-2 gap-3">
                                    <div class="bg-white rounded-lg border border-[var(--border-subtle)] p-3">
                                        <div class="text-xs text-[var(--ink-secondary)]">&lambda;<sub>maks</sub></div>
                                        <div id="ahpLambdaVal" class="mt-0.5 text-lg font-extrabold font-num text-[var(--ink-primary)]">-</div>
                                    </div>
                                    <div class="bg-white rounded-lg border border-[var(--border-subtle)] p-3">
                                        <div class="text-xs text-[var(--ink-secondary)]">Consistency Index (CI)</div>
                                        <div id="ahpCiVal" class="mt-0.5 text-lg font-extrabold font-num text-[var(--ink-primary)]">-</div>
                                    </div>
                                    <div class="bg-white rounded-lg border border-[var(--border-subtle)] p-3">
                                        <div class="text-xs text-[var(--ink-secondary)]">Random Index (RI, n=5)</div>
                                        <div id="ahpRiVal" class="mt-0.5 text-lg font-extrabold font-num text-[var(--ink-primary)]">1.12</div>
                                    </div>
                                    <div class="bg-white rounded-lg border border-[var(--border-subtle)] p-3">
                                        <div class="text-xs text-[var(--ink-secondary)]">Consistency Ratio (CR)</div>
                                        <div id="ahpCrVal" class="mt-0.5 text-lg font-extrabold font-num text-[var(--accent)]">-</div>
                                    </div>
                                </div>
                                <p id="ahpStatusMsg" class="mt-3 text-xs sm:text-sm text-[var(--ink-primary)] leading-relaxed">-</p>
                            </div>

                            <div class="editorial-card p-5">
                                <h2 class="text-base font-bold text-[var(--ink-primary)]">Kriteria mana yang paling memengaruhi peringkat?</h2>
                                <p class="text-xs text-[var(--ink-secondary)] mb-3">Distribusi bobot prioritas AHP dengan jumlah &Sigma;w<sub>j</sub> = 1,0000 (100%).</p>
                                <div class="h-[225px] relative">
                                    <canvas id="chartAhpWeights" role="img" aria-label="Grafik batang persentase bobot prioritas lima kriteria AHP"></canvas>
                                </div>
                            </div>
                        </div>
                    </div>
                </section>

                <section id="panel-audit" class="tab-panel hidden space-y-5" role="tabpanel" aria-labelledby="tab-audit">
                    <div class="editorial-card p-5">
                        <h2 class="text-lg font-bold text-[var(--ink-primary)]">Audit Trail &amp; Transparansi Perhitungan Manual (AHP + SAW)</h2>
                        <p class="text-xs sm:text-sm text-[var(--ink-secondary)] mt-1">Seluruh tabel dihitung langsung oleh Rust Engine (<code class="font-num bg-[var(--surface-subtle)] px-1.5 py-0.5 rounded">f64</code>) dan cocok hingga 4 angka di belakang koma terhadap perhitungan manual laporan.</p>
                    </div>

                    <div class="grid grid-cols-1 xl:grid-cols-2 gap-5">
                        <div class="editorial-card p-5">
                            <h3 class="text-sm font-bold text-[var(--ink-primary)] mb-3">Matriks Pairwise AHP (A) &amp; Jumlah Kolom</h3>
                            <div class="table-scroll overflow-x-auto">
                                <table class="w-full text-xs font-num border-collapse">
                                    <thead class="bg-[var(--accent-soft)] border-b border-[var(--border-subtle)] text-[var(--ink-primary)]">
                                        <tr><th scope="col" class="px-2.5 py-2 text-left">Kriteria</th><th scope="col" class="px-2.5 py-2 text-right">C1</th><th scope="col" class="px-2.5 py-2 text-right">C2</th><th scope="col" class="px-2.5 py-2 text-right">C3</th><th scope="col" class="px-2.5 py-2 text-right">C4</th><th scope="col" class="px-2.5 py-2 text-right">C5</th></tr>
                                    </thead>
                                    <tbody id="auditPairwiseBody" class="divide-y divide-[var(--border-subtle)]"></tbody>
                                </table>
                            </div>
                        </div>

                        <div class="editorial-card p-5">
                            <h3 class="text-sm font-bold text-[var(--ink-primary)] mb-3">Matriks Normalisasi AHP &amp; Bobot Prioritas (w)</h3>
                            <div class="table-scroll overflow-x-auto">
                                <table class="w-full text-xs font-num border-collapse">
                                    <thead class="bg-[var(--accent-soft)] border-b border-[var(--border-subtle)] text-[var(--ink-primary)]">
                                        <tr><th scope="col" class="px-2 py-2 text-left">Kriteria</th><th scope="col" class="px-2 py-2 text-right">C1</th><th scope="col" class="px-2 py-2 text-right">C2</th><th scope="col" class="px-2 py-2 text-right">C3</th><th scope="col" class="px-2 py-2 text-right">C4</th><th scope="col" class="px-2 py-2 text-right">C5</th><th scope="col" class="px-2 py-2 text-right text-[var(--accent)]">Bobot w</th></tr>
                                    </thead>
                                    <tbody id="auditNormAhpBody" class="divide-y divide-[var(--border-subtle)]"></tbody>
                                </table>
                            </div>
                        </div>
                    </div>

                    <div class="editorial-card p-5">
                        <h3 class="text-sm font-bold text-[var(--ink-primary)] mb-3">Uji Konsistensi AHP (Weighted Sum, Consistency Vector, &lambda;<sub>maks</sub>, CI, CR)</h3>
                        <div class="grid grid-cols-1 lg:grid-cols-12 gap-4">
                            <div class="lg:col-span-8 table-scroll overflow-x-auto">
                                <table class="w-full text-xs font-num border-collapse">
                                    <thead class="bg-[var(--accent-soft)] border-b border-[var(--border-subtle)] text-[var(--ink-primary)]">
                                        <tr><th scope="col" class="px-3 py-2 text-left">Kriteria</th><th scope="col" class="px-3 py-2 text-right">Bobot (w<sub>i</sub>)</th><th scope="col" class="px-3 py-2 text-right">Weighted Sum (A &times; W)</th><th scope="col" class="px-3 py-2 text-right">Consistency Vector (WS / w)</th></tr>
                                    </thead>
                                    <tbody id="auditConsistencyBody" class="divide-y divide-[var(--border-subtle)]"></tbody>
                                </table>
                            </div>
                            <div id="auditConsistencySummary" class="lg:col-span-4 rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-4 font-num text-xs space-y-2"></div>
                        </div>
                    </div>

                    <div class="grid grid-cols-1 xl:grid-cols-2 gap-5">
                        <div class="editorial-card p-5">
                            <h3 class="text-sm font-bold text-[var(--ink-primary)] mb-3">Acuan Nilai Ekstrem SAW (min Cost / max Benefit)</h3>
                            <div class="table-scroll overflow-x-auto">
                                <table class="w-full text-xs font-num border-collapse">
                                    <thead class="bg-[var(--accent-soft)] border-b border-[var(--border-subtle)] text-[var(--ink-primary)]">
                                        <tr><th scope="col" class="px-2.5 py-2 text-left">Kode</th><th scope="col" class="px-2.5 py-2 text-left">Kriteria</th><th scope="col" class="px-2.5 py-2 text-center">Kategori</th><th scope="col" class="px-2.5 py-2 text-right">Min</th><th scope="col" class="px-2.5 py-2 text-right">Max</th><th scope="col" class="px-2.5 py-2 text-right">Acuan</th></tr>
                                    </thead>
                                    <tbody id="auditExtremeBody" class="divide-y divide-[var(--border-subtle)]"></tbody>
                                </table>
                            </div>
                        </div>

                        <div class="editorial-card p-5">
                            <h3 class="text-sm font-bold text-[var(--ink-primary)] mb-3">Substitusi Rumus Manual V<sub>i</sub> (3 Peringkat Teratas)</h3>
                            <div id="auditTop3Formulas" class="space-y-2.5"></div>
                        </div>
                    </div>

                    <div class="editorial-card overflow-hidden">
                        <div class="p-5 border-b border-[var(--border-subtle)] flex items-end justify-between gap-3 flex-wrap">
                            <div>
                                <h3 class="text-base font-bold text-[var(--ink-primary)]">Matriks Keputusan (X), Normalisasi (R), dan Nilai Preferensi (V<sub>i</sub>)</h3>
                                <p class="text-xs text-[var(--ink-secondary)] mt-0.5">Pilih tampilan matriks untuk mencocokkan nilai setiap paket.</p>
                            </div>
                            <div class="flex items-end gap-3 flex-wrap w-full sm:w-auto">
                                <div class="flex-1 sm:flex-initial min-w-[190px]">
                                    <label for="auditSearch" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">Filter paket</label>
                                    <input id="auditSearch" type="search" placeholder="Kode atau nama paket" class="control-input w-full sm:w-52" />
                                </div>
                                <div class="min-w-[210px]">
                                    <label for="auditModeSelect" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">Jenis matriks</label>
                                    <select id="auditModeSelect" class="control-input w-full">
                                        <option value="R">Matriks R (Ternormalisasi) + Vi</option>
                                        <option value="X">Matriks X (Data Asli) + Vi</option>
                                        <option value="W">Perkalian Bobot (wj &times; rij) + Vi</option>
                                    </select>
                                </div>
                            </div>
                        </div>
                        <div class="table-scroll overflow-x-auto max-h-[500px]">
                            <table class="data-table w-full text-xs font-num border-collapse">
                                <thead id="auditMatrixHead" class="sticky top-0 bg-[var(--accent-soft)] text-[var(--ink-primary)] border-b border-[var(--border-subtle)] z-10"></thead>
                                <tbody id="auditMatrixBody" class="divide-y divide-[var(--border-subtle)]"></tbody>
                            </table>
                        </div>
                    </div>
                </section>

                <section id="panel-analysis" class="tab-panel hidden space-y-6" role="tabpanel" aria-labelledby="tab-analysis">
                    <div class="editorial-card p-5 space-y-5">
                        <div>
                            <h2 class="text-lg font-bold text-[var(--ink-primary)]">Sensitivity &amp; Scenario Analysis (Preset Profil &amp; Slider Bobot)</h2>
                            <p class="text-xs sm:text-sm text-[var(--ink-secondary)] mt-0.5">Uji ketahanan rekomendasi terhadap perubahan bobot menggunakan korelasi <em>Spearman's Rho</em> (&rho;) dan deteksi <em>Rank Reversal</em>.</p>
                        </div>

                        <div id="scenarioButtons" class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-3">
                            <button data-scenario="baseline" type="button" class="scenario-btn text-left p-4 rounded-lg border-2 border-[var(--accent)] bg-[var(--accent-soft)] min-h-11 transition">
                                <div class="text-sm font-bold text-[var(--ink-primary)]">Baseline AHP Jurnal</div>
                                <div class="text-xs text-[var(--ink-secondary)] mt-0.5">Bobot Siregar &amp; Wulandari (2021)</div>
                            </button>
                            <button data-scenario="hemat_biaya" type="button" class="scenario-btn text-left p-4 rounded-lg border border-[var(--border-control)] hover:border-[var(--accent)] bg-white min-h-11 transition">
                                <div class="text-sm font-bold text-[var(--ink-primary)]">Hemat Biaya / Mahasiswa</div>
                                <div class="text-xs text-[var(--ink-secondary)] mt-0.5">C1 Harga (52%) &amp; C5 Reg (18%)</div>
                            </button>
                            <button data-scenario="wfh_gaming" type="button" class="scenario-btn text-left p-4 rounded-lg border border-[var(--border-control)] hover:border-[var(--accent)] bg-white min-h-11 transition">
                                <div class="text-sm font-bold text-[var(--ink-primary)]">Kecepatan Tinggi / WFH</div>
                                <div class="text-xs text-[var(--ink-secondary)] mt-0.5">C3 Speed (48%) &amp; C2 Area (22%)</div>
                            </button>
                            <button data-scenario="hiburan_keluarga" type="button" class="scenario-btn text-left p-4 rounded-lg border border-[var(--border-control)] hover:border-[var(--accent)] bg-white min-h-11 transition">
                                <div class="text-sm font-bold text-[var(--ink-primary)]">Jangkauan &amp; TV Keluarga</div>
                                <div class="text-xs text-[var(--ink-secondary)] mt-0.5">C4 TV Kabel (30%) &amp; C2 Area (25%)</div>
                            </button>
                        </div>

                        <div class="grid grid-cols-1 xl:grid-cols-12 gap-5">
                            <div class="xl:col-span-5 rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-4 space-y-3">
                                <div class="flex items-center justify-between gap-2">
                                    <span class="text-sm font-bold text-[var(--ink-primary)]">Slider Bobot Dinamis</span>
                                    <span id="sliderTotalBadge" class="status-chip status-chip-ok font-num">Total: 100.0%</span>
                                </div>
                                <div class="space-y-3 text-xs sm:text-sm">
                                    <div>
                                        <div class="flex justify-between mb-1"><label for="sliderC1">C1 Harga Bulanan (Cost)</label><strong id="sliderC1Val" class="font-num">33.4%</strong></div>
                                        <input id="sliderC1" type="range" min="0" max="100" step="0.5" value="33.4" class="w-full h-7" />
                                    </div>
                                    <div>
                                        <div class="flex justify-between mb-1"><label for="sliderC2">C2 Area Didukung (Benefit)</label><strong id="sliderC2Val" class="font-num">29.7%</strong></div>
                                        <input id="sliderC2" type="range" min="0" max="100" step="0.5" value="29.7" class="w-full h-7" />
                                    </div>
                                    <div>
                                        <div class="flex justify-between mb-1"><label for="sliderC3">C3 Kecepatan Internet (Benefit)</label><strong id="sliderC3Val" class="font-num">21.6%</strong></div>
                                        <input id="sliderC3" type="range" min="0" max="100" step="0.5" value="21.6" class="w-full h-7" />
                                    </div>
                                    <div>
                                        <div class="flex justify-between mb-1"><label for="sliderC4">C4 TV Kabel (Benefit)</label><strong id="sliderC4Val" class="font-num">7.2%</strong></div>
                                        <input id="sliderC4" type="range" min="0" max="100" step="0.5" value="7.2" class="w-full h-7" />
                                    </div>
                                    <div>
                                        <div class="flex justify-between mb-1"><label for="sliderC5">C5 Biaya Registrasi (Cost)</label><strong id="sliderC5Val" class="font-num">8.1%</strong></div>
                                        <input id="sliderC5" type="range" min="0" max="100" step="0.5" value="8.1" class="w-full h-7" />
                                    </div>
                                </div>
                                <div class="flex gap-2.5 pt-1 flex-wrap">
                                    <button id="btnNormalizeSliders" type="button" class="btn-secondary">Normalisasi 100%</button>
                                    <button id="btnRunCustomSens" type="button" class="btn-primary flex-1">Uji Bobot Custom</button>
                                </div>
                            </div>

                            <div class="xl:col-span-7 flex flex-col gap-4">
                                <div id="sensitivityMetaBox" class="rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-4 text-sm"></div>
                                <div class="editorial-card p-4">
                                    <h3 class="text-sm font-bold text-[var(--ink-primary)] mb-2">Bagaimana skor Top 10 bergeser dibanding Baseline AHP?</h3>
                                    <div class="h-[235px] relative">
                                        <canvas id="chartSensitivity" role="img" aria-label="Grafik perbandingan skor Top 10 antara Baseline AHP dan skenario aktif"></canvas>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <div>
                            <h3 class="text-sm font-bold text-[var(--ink-primary)] mb-2">Ringkasan Perbandingan 4 Skenario Preset</h3>
                            <div class="table-scroll overflow-x-auto rounded-lg border border-[var(--border-subtle)]">
                                <table class="w-full text-xs sm:text-sm text-left border-collapse">
                                    <thead class="bg-[var(--accent-soft)] text-[var(--ink-primary)] border-b border-[var(--border-subtle)] text-xs">
                                        <tr>
                                            <th scope="col" class="px-3.5 py-2.5 font-bold">Skenario</th>
                                            <th scope="col" class="px-3.5 py-2.5 font-bold">Bobot (C1-C5)</th>
                                            <th scope="col" class="px-3.5 py-2.5 font-bold">Rekomendasi #1</th>
                                            <th scope="col" class="px-3.5 py-2.5 font-bold text-right">Skor V<sub>1</sub></th>
                                            <th scope="col" class="px-3.5 py-2.5 font-bold text-center">Rank Reversal</th>
                                            <th scope="col" class="px-3.5 py-2.5 font-bold text-right">Spearman &rho;</th>
                                            <th scope="col" class="px-3.5 py-2.5 font-bold">Interpretasi</th>
                                        </tr>
                                    </thead>
                                    <tbody id="scenariosSummaryBody" class="divide-y divide-[var(--border-subtle)]"></tbody>
                                </table>
                            </div>
                        </div>
                    </div>

                    <div class="editorial-card p-5 space-y-4">
                        <div class="flex items-start justify-between gap-3 flex-wrap">
                            <div>
                                <h2 class="text-lg font-bold text-[var(--ink-primary)]">What-If Analysis (Simulasi Perubahan Kriteria Paket)</h2>
                                <p class="text-xs sm:text-sm text-[var(--ink-secondary)] mt-0.5">Ubah nilai satu atau beberapa kriteria pada satu paket untuk melihat dampak skor dan peringkat SAW.</p>
                            </div>
                            <button id="btnPresetPromoA31" type="button" class="btn-secondary">Muat Skenario Promo A31</button>
                        </div>
                        <div class="grid grid-cols-1 xl:grid-cols-12 gap-5">
                            <div class="xl:col-span-5 rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-4 space-y-3 text-xs sm:text-sm">
                                <div>
                                    <label for="whatIfTarget" class="block font-semibold text-[var(--ink-primary)] mb-1">Paket Alternatif Target</label>
                                    <select id="whatIfTarget" class="control-input w-full"></select>
                                </div>
                                <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                                    <div>
                                        <label for="whatIfC1" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">C1 Harga Bulanan (Rp)</label>
                                        <input id="whatIfC1" type="number" min="1" step="1000" class="control-input w-full font-num" />
                                    </div>
                                    <div>
                                        <label for="whatIfC2" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">C2 Area (1-100)</label>
                                        <input id="whatIfC2" type="number" min="1" max="100" step="1" class="control-input w-full font-num" />
                                    </div>
                                    <div>
                                        <label for="whatIfC3" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">C3 Kecepatan (Mbps)</label>
                                        <input id="whatIfC3" type="number" min="1" step="5" class="control-input w-full font-num" />
                                    </div>
                                    <div>
                                        <label for="whatIfC4" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">C4 TV Kabel (1-100)</label>
                                        <input id="whatIfC4" type="number" min="1" max="100" step="1" class="control-input w-full font-num" />
                                    </div>
                                    <div class="sm:col-span-2">
                                        <label for="whatIfC5" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">C5 Biaya Registrasi (Rp, wajib &gt; 0)</label>
                                        <input id="whatIfC5" type="number" min="1" step="5000" class="control-input w-full font-num" />
                                    </div>
                                </div>
                                <div class="flex gap-2.5 flex-wrap">
                                    <button id="btnRunWhatIf" type="button" class="btn-primary flex-1">Jalankan Simulasi What-If</button>
                                    <button id="btnResetWhatIf" type="button" class="btn-secondary">Reset Nilai</button>
                                </div>
                            </div>
                            <div id="whatIfResultBox" class="xl:col-span-7 editorial-card p-5 flex flex-col justify-center text-sm text-[var(--ink-secondary)]">
                                <p class="text-center">Pilih paket dan ubah nilai kriteria di sebelah kiri, lalu klik <strong>Jalankan Simulasi What-If</strong> untuk melihat hasil perbandingan sebelum dan sesudah.</p>
                            </div>
                        </div>
                    </div>

                    <div class="editorial-card p-5 space-y-4">
                        <div>
                            <h2 class="text-lg font-bold text-[var(--ink-primary)]">Goal Seeking Calculator (Pencarian Target Input)</h2>
                            <p class="text-xs sm:text-sm text-[var(--ink-secondary)] mt-0.5">Hitung nilai target eksak satu kriteria agar alternatif target melampaui rivalnya tanpa mengubah bobot AHP.</p>
                        </div>
                        <div class="grid grid-cols-1 xl:grid-cols-12 gap-5">
                            <div class="xl:col-span-5 rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-4 space-y-3 text-xs sm:text-sm">
                                <div>
                                    <label for="goalTarget" class="block font-semibold text-[var(--ink-primary)] mb-1">Alternatif Target (Yang Ingin Menyalip)</label>
                                    <select id="goalTarget" class="control-input w-full"></select>
                                </div>
                                <div>
                                    <label for="goalRival" class="block font-semibold text-[var(--ink-primary)] mb-1">Alternatif Rival (Yang Ingin Disalip)</label>
                                    <select id="goalRival" class="control-input w-full"></select>
                                </div>
                                <div>
                                    <label for="goalCriterion" class="block font-semibold text-[var(--ink-primary)] mb-1">Kriteria yang Diubah</label>
                                    <select id="goalCriterion" class="control-input w-full">
                                        <option value="c1_harga_bulanan">C1: Harga Bulanan (Cost, Rp)</option>
                                        <option value="c2_area">C2: Area yang Didukung (Benefit, 1-100)</option>
                                        <option value="c3_kecepatan">C3: Kecepatan Internet (Benefit, Mbps)</option>
                                        <option value="c4_tv_kabel">C4: Ketersediaan TV Kabel (Benefit, 1-100)</option>
                                        <option value="c5_biaya_registrasi">C5: Biaya Registrasi (Cost, Rp)</option>
                                    </select>
                                </div>
                                <button id="btnRunGoalSeeking" type="button" class="btn-primary w-full">Hitung Target Goal Seeking</button>
                            </div>
                            <div id="goalResultBox" class="xl:col-span-7 editorial-card p-5 flex flex-col justify-center text-sm text-[var(--ink-secondary)]">
                                <p class="text-center">Pilih alternatif target, rival, dan kriteria lalu klik <strong>Hitung Target Goal Seeking</strong> untuk menghitung titik impas dan target rekomendasi.</p>
                            </div>
                        </div>
                    </div>
                </section>
            </main>

            <footer class="border-t border-[var(--border-subtle)] bg-[var(--surface-card)] px-4 sm:px-6 lg:px-8 py-4 text-xs text-[var(--ink-secondary)] flex items-center justify-between gap-3 flex-wrap">
                <div>Sistem Pendukung Keputusan Pemilihan Provider Internet Rumah (Topik 12). Acuan kriteria: Siregar &amp; Wulandari (2021).</div>
                <div class="font-num">Laravel 13 · Rust f64 Engine · MySQL 8 · Offline-Safe</div>
            </footer>
        </div>
    </div>

    <div id="altModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-[#14231F]/60 p-4" role="dialog" aria-modal="true" aria-labelledby="altModalTitle">
        <div class="bg-[var(--surface-card)] rounded-xl border border-[var(--border-subtle)] shadow-xl w-full max-w-lg max-h-[90dvh] overflow-y-auto">
            <div class="px-5 py-4 border-b border-[var(--border-subtle)] flex items-center justify-between gap-2">
                <h2 id="altModalTitle" class="text-base font-bold text-[var(--ink-primary)]">Tambah Alternatif Paket ISP</h2>
                <button id="btnCloseAltModal" type="button" aria-label="Tutup dialog formulir alternatif" class="inline-flex items-center justify-center w-11 h-11 rounded-lg border border-transparent hover:border-[var(--border-control)] hover:bg-[var(--surface-subtle)] text-[var(--ink-primary)] text-xl leading-none">&times;</button>
            </div>
            <form id="altForm" class="p-5 space-y-3 text-sm">
                <input id="altFormMode" type="hidden" value="create" />
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                        <label for="formKode" class="block text-xs font-semibold text-[var(--ink-primary)] mb-1">Kode Alternatif *</label>
                        <input id="formKode" type="text" required pattern="[A-Za-z0-9_-]{1,20}" placeholder="Contoh: A51" class="control-input w-full font-num uppercase" />
                    </div>
                    <div>
                        <label for="formProvider" class="block text-xs font-semibold text-[var(--ink-primary)] mb-1">Provider *</label>
                        <input id="formProvider" type="text" required placeholder="Contoh: Biznet" class="control-input w-full" />
                    </div>
                </div>
                <div>
                    <label for="formNama" class="block text-xs font-semibold text-[var(--ink-primary)] mb-1">Nama Paket Alternatif *</label>
                    <input id="formNama" type="text" required placeholder="Contoh: Biznet Home 200 Mbps" class="control-input w-full" />
                </div>
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                        <label for="formC1" class="block text-xs font-semibold text-[var(--ink-primary)] mb-1">C1 Harga Bulanan (Rp) *</label>
                        <input id="formC1" type="number" required min="1" step="1000" class="control-input w-full font-num" />
                    </div>
                    <div>
                        <label for="formC2" class="block text-xs font-semibold text-[var(--ink-primary)] mb-1">C2 Area Didukung (1-100) *</label>
                        <input id="formC2" type="number" required min="1" max="100" step="1" class="control-input w-full font-num" />
                    </div>
                    <div>
                        <label for="formC3" class="block text-xs font-semibold text-[var(--ink-primary)] mb-1">C3 Kecepatan (Mbps) *</label>
                        <input id="formC3" type="number" required min="1" step="1" class="control-input w-full font-num" />
                    </div>
                    <div>
                        <label for="formC4" class="block text-xs font-semibold text-[var(--ink-primary)] mb-1">C4 TV Kabel (1-100) *</label>
                        <input id="formC4" type="number" required min="1" max="100" step="1" class="control-input w-full font-num" />
                    </div>
                    <div class="sm:col-span-2">
                        <label for="formC5" class="block text-xs font-semibold text-[var(--ink-primary)] mb-1">C5 Biaya Registrasi (Rp, &gt; 0) *</label>
                        <input id="formC5" type="number" required min="1" step="1000" class="control-input w-full font-num" />
                    </div>
                </div>
                <div class="pt-3 border-t border-[var(--border-subtle)] flex justify-end gap-2.5 flex-wrap">
                    <button id="btnCancelAltModal" type="button" class="btn-secondary">Batal</button>
                    <button type="submit" class="btn-primary">Simpan ke MySQL</button>
                </div>
            </form>
        </div>
    </div>

    <div id="confirmModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-[#14231F]/60 p-4" role="dialog" aria-modal="true" aria-labelledby="confirmTitle">
        <div class="bg-[var(--surface-card)] rounded-xl border border-[var(--border-subtle)] shadow-xl w-full max-w-md p-5 space-y-4">
            <h2 id="confirmTitle" class="text-base font-bold text-[var(--ink-primary)]">Konfirmasi Aksi</h2>
            <p id="confirmBody" class="text-sm text-[var(--ink-secondary)] leading-relaxed"></p>
            <div class="flex justify-end gap-2.5">
                <button id="btnConfirmCancel" type="button" class="btn-secondary">Batal</button>
                <button id="btnConfirmOk" type="button" class="btn-danger-solid">Lanjutkan</button>
            </div>
        </div>
    </div>
</body>
</html>
