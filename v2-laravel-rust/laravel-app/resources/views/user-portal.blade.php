<!DOCTYPE html>
<html lang="id" class="h-full">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="csrf-token" content="{{ csrf_token() }}" />
    <title>Pilih Internet Rumah | Rekomendasi Paket Provider ISP</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
    @vite(['resources/css/app.css', 'resources/js/portal.js'])
</head>
<body class="min-h-full bg-[var(--surface-canvas)] text-[var(--ink-primary)] antialiased flex flex-col">
    <a href="#mainContent" class="skip-link">Lewati ke konten utama</a>

    <header class="bg-[var(--surface-card)] border-b border-[var(--border-subtle)] px-4 sm:px-6 lg:px-8 py-3.5">
        <div class="max-w-6xl mx-auto flex items-center justify-between gap-4 flex-wrap">
            <a href="{{ route('user.portal') }}" class="flex items-center gap-3 min-h-11">
                <span class="w-10 h-10 rounded-lg bg-[var(--accent)] text-white font-num text-xs font-bold flex items-center justify-center shrink-0" aria-hidden="true">SPK</span>
                <div>
                    <div class="font-editorial text-base font-bold text-[var(--ink-primary)] leading-tight">Pilih Internet Rumah</div>
                    <div class="text-xs text-[var(--ink-secondary)]">Rekomendasi 50 paket dari 10 provider ISP</div>
                </div>
            </a>

            <nav aria-label="Navigasi portal" class="flex items-center gap-2.5 flex-wrap">
                <a href="#hasilRekomendasi" class="btn-secondary">Lihat Hasil</a>
                @auth
                    <a href="{{ route('admin.dashboard') }}" class="btn-primary">Buka Panel Admin</a>
                @else
                    <a href="{{ route('login') }}" class="btn-secondary">Masuk Panel Admin</a>
                @endauth
            </nav>
        </div>
    </header>

    <main id="mainContent" tabindex="-1" class="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
        <section class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
            <div class="lg:col-span-5 space-y-5 lg:pt-2">
                <p class="font-num text-xs font-bold text-[var(--accent)] tracking-wide">Pencari Paket Internet Rumah</p>
                <h1 class="text-3xl sm:text-4xl font-extrabold text-[var(--ink-primary)] leading-[1.12] tracking-tight">
                    Temukan paket internet yang paling pas dengan kebutuhan rumah Anda.
                </h1>
                <p class="text-sm sm:text-base text-[var(--ink-secondary)] leading-relaxed">
                    Pilih gaya pemakaian dan batas anggaran Anda. Sistem membantu menyaring 50 paket dari 10 provider lalu menyajikan pilihan terbaik lengkap dengan alasannya.
                </p>
                <dl class="grid grid-cols-3 gap-3 pt-4 border-t border-[var(--border-subtle)]">
                    <div>
                        <dt class="text-[11px] text-[var(--ink-secondary)]">Paket Tersedia</dt>
                        <dd class="font-editorial text-xl font-extrabold text-[var(--ink-primary)] mt-0.5">50</dd>
                    </div>
                    <div>
                        <dt class="text-[11px] text-[var(--ink-secondary)]">Provider ISP</dt>
                        <dd class="font-editorial text-xl font-extrabold text-[var(--ink-primary)] mt-0.5">10</dd>
                    </div>
                    <div>
                        <dt class="text-[11px] text-[var(--ink-secondary)]">Aspek Penilaian</dt>
                        <dd class="font-editorial text-xl font-extrabold text-[var(--ink-primary)] mt-0.5">5</dd>
                    </div>
                </dl>
            </div>

            <form id="recommendForm" class="lg:col-span-7 editorial-card border-t-4 border-t-[var(--accent)] p-5 sm:p-6 space-y-5">
                <fieldset class="space-y-3">
                    <legend class="text-base font-bold text-[var(--ink-primary)] font-editorial">1. Apa prioritas utama Anda saat ini?</legend>
                    <div id="profileCards" class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                        <button type="button" data-profile="seimbang" aria-pressed="true" class="profile-opt text-left p-3.5 rounded-lg border-2 border-[var(--accent)] bg-[var(--accent-soft)] min-h-11 transition">
                            <div class="text-sm font-bold text-[var(--ink-primary)]">Seimbang (Standar Rumah)</div>
                            <div class="text-xs text-[var(--ink-secondary)] mt-0.5">Kombinasi harga, jangkauan area, dan kecepatan.</div>
                        </button>
                        <button type="button" data-profile="hemat" aria-pressed="false" class="profile-opt text-left p-3.5 rounded-lg border border-[var(--border-control)] hover:border-[var(--accent)] bg-white min-h-11 transition">
                            <div class="text-sm font-bold text-[var(--ink-primary)]">Hemat Biaya / Anak Kos</div>
                            <div class="text-xs text-[var(--ink-secondary)] mt-0.5">Fokus tarif bulanan dan biaya pasang termurah.</div>
                        </button>
                        <button type="button" data-profile="kencang" aria-pressed="false" class="profile-opt text-left p-3.5 rounded-lg border border-[var(--border-control)] hover:border-[var(--accent)] bg-white min-h-11 transition">
                            <div class="text-sm font-bold text-[var(--ink-primary)]">Kerja Remote &amp; Gaming</div>
                            <div class="text-xs text-[var(--ink-secondary)] mt-0.5">Utamakan kecepatan tinggi untuk banyak perangkat.</div>
                        </button>
                        <button type="button" data-profile="keluarga" aria-pressed="false" class="profile-opt text-left p-3.5 rounded-lg border border-[var(--border-control)] hover:border-[var(--accent)] bg-white min-h-11 transition">
                            <div class="text-sm font-bold text-[var(--ink-primary)]">Keluarga &amp; TV Kabel</div>
                            <div class="text-xs text-[var(--ink-secondary)] mt-0.5">Prioritaskan hiburan TV kabel dan area luas.</div>
                        </button>
                    </div>

                    <button id="btnToggleCustom" type="button" aria-expanded="false" aria-controls="customPriorityPanel" class="btn-secondary w-full justify-between text-left text-xs sm:text-sm">
                        <span>Atur tingkat kepentingan sendiri (opsional)</span>
                        <span id="customToggleLabel" class="font-num text-xs text-[var(--accent)]">Buka</span>
                    </button>

                    <div id="customPriorityPanel" class="hidden rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-4 space-y-3 text-xs sm:text-sm">
                        <p class="text-xs text-[var(--ink-secondary)]">Geser dari <strong>0 (Abaikan)</strong> sampai <strong>5 (Sangat Penting)</strong>. Sistem menyesuaikan prioritas secara otomatis.</p>
                        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                            <div>
                                <div class="flex justify-between mb-1"><label for="prioHarga">Harga bulanan murah</label><strong id="prioHargaVal" class="font-num">4 / 5</strong></div>
                                <input id="prioHarga" type="range" min="0" max="5" step="1" value="4" class="w-full h-7" />
                            </div>
                            <div>
                                <div class="flex justify-between mb-1"><label for="prioArea">Cakupan area luas</label><strong id="prioAreaVal" class="font-num">4 / 5</strong></div>
                                <input id="prioArea" type="range" min="0" max="5" step="1" value="4" class="w-full h-7" />
                            </div>
                            <div>
                                <div class="flex justify-between mb-1"><label for="prioSpeed">Kecepatan tinggi</label><strong id="prioSpeedVal" class="font-num">3 / 5</strong></div>
                                <input id="prioSpeed" type="range" min="0" max="5" step="1" value="3" class="w-full h-7" />
                            </div>
                            <div>
                                <div class="flex justify-between mb-1"><label for="prioTv">Ada layanan TV kabel</label><strong id="prioTvVal" class="font-num">1 / 5</strong></div>
                                <input id="prioTv" type="range" min="0" max="5" step="1" value="1" class="w-full h-7" />
                            </div>
                            <div class="sm:col-span-2">
                                <div class="flex justify-between mb-1"><label for="prioReg">Biaya pasang awal murah</label><strong id="prioRegVal" class="font-num">2 / 5</strong></div>
                                <input id="prioReg" type="range" min="0" max="5" step="1" value="2" class="w-full h-7" />
                            </div>
                        </div>
                    </div>
                </fieldset>

                <fieldset class="pt-4 border-t border-[var(--border-subtle)] space-y-3">
                    <legend class="text-base font-bold text-[var(--ink-primary)] font-editorial">2. Batas kebutuhan praktis (opsional)</legend>
                    <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
                        <div>
                            <label for="filterBudget" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">Budget bulanan maksimal</label>
                            <select id="filterBudget" class="control-input w-full">
                                <option value="">Semua budget</option>
                                <option value="250000">Maks Rp 250.000</option>
                                <option value="350000">Maks Rp 350.000</option>
                                <option value="500000">Maks Rp 500.000</option>
                                <option value="650000">Maks Rp 650.000</option>
                            </select>
                        </div>
                        <div>
                            <label for="filterSpeed" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">Kecepatan minimal</label>
                            <select id="filterSpeed" class="control-input w-full">
                                <option value="">Semua kecepatan</option>
                                <option value="50">Minimal 50 Mbps</option>
                                <option value="100">Minimal 100 Mbps</option>
                                <option value="200">Minimal 200 Mbps</option>
                            </select>
                        </div>
                        <div>
                            <label for="filterProvider" class="block text-xs font-semibold text-[var(--ink-secondary)] mb-1">Provider tertentu</label>
                            <select id="filterProvider" class="control-input w-full">
                                <option value="all">Semua Provider</option>
                            </select>
                        </div>
                    </div>
                </fieldset>

                <div class="pt-2 flex items-center justify-between gap-3 flex-wrap">
                    <button id="btnResetPortal" type="button" class="btn-secondary">Atur Ulang</button>
                    <button id="btnFindBest" type="submit" class="btn-primary px-6">Cari Rekomendasi Terbaik</button>
                </div>
            </form>
        </section>

        <section id="hasilRekomendasi" aria-live="polite" class="space-y-6">
            <div id="portalLoading" role="status" class="hidden editorial-card p-5 flex items-center gap-3 text-sm text-[var(--ink-secondary)]">
                <span class="inline-block w-4 h-4 rounded-full border-2 border-[var(--accent)] border-t-transparent animate-spin" aria-hidden="true"></span>
                <span>Mencari paket internet yang paling sesuai dengan kebutuhan Anda...</span>
            </div>

            <div id="portalError" role="alert" class="hidden rounded-xl border border-[var(--danger)] bg-[var(--danger-soft)] p-5 flex items-start justify-between gap-4 flex-wrap">
                <div class="space-y-1">
                    <h2 class="text-base font-bold text-[var(--danger)]">Gagal memuat rekomendasi</h2>
                    <p id="portalErrorText" class="text-sm text-[var(--danger)]"></p>
                </div>
                <button id="btnPortalRetry" type="button" class="btn-danger-solid">Coba Lagi</button>
            </div>

            <div id="portalEmpty" class="hidden editorial-card p-8 text-center space-y-3">
                <h2 class="text-lg font-bold text-[var(--ink-primary)]">Belum ada paket yang cocok dengan kombinasi batas tersebut</h2>
                <p class="text-sm text-[var(--ink-secondary)] max-w-lg mx-auto">Coba naikkan batas budget bulanan atau turunkan kecepatan minimal agar lebih banyak paket bisa dibandingkan.</p>
                <button id="btnClearFilters" type="button" class="btn-primary">Hapus Batas Filter</button>
            </div>

            <div id="portalResultsWrap" class="hidden space-y-6">
                <div class="flex items-end justify-between gap-4 flex-wrap border-b border-[var(--border-subtle)] pb-4">
                    <div>
                        <h2 id="resultHeading" class="text-xl sm:text-2xl font-extrabold text-[var(--ink-primary)] tracking-tight">Rekomendasi Terbaik untuk Anda</h2>
                        <p id="resultSubheading" class="text-xs sm:text-sm text-[var(--ink-secondary)] mt-1"></p>
                    </div>
                    <div class="flex items-center gap-3 flex-wrap">
                        <div id="resultCountMeta" class="font-num text-xs font-semibold text-[var(--ink-secondary)]"></div>
                        <button id="btnCompareTop3" type="button" class="btn-secondary text-xs">Bandingkan Top 3</button>
                    </div>
                </div>

                <div class="grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch">
                    <article id="topPickCard" class="lg:col-span-7 editorial-card border-t-4 border-t-[var(--accent)] p-5 sm:p-6 flex flex-col justify-between gap-5"></article>
                    <div class="lg:col-span-5 flex flex-col gap-4">
                        <h3 class="font-editorial text-base font-bold text-[var(--ink-primary)]">Alternatif Pilihan Lainnya (#2 &amp; #3)</h3>
                        <div id="runnerUpCards" class="flex-1 flex flex-col gap-4"></div>
                    </div>
                </div>

                <div class="editorial-card overflow-hidden">
                    <div class="p-5 border-b border-[var(--border-subtle)] flex items-center justify-between gap-3 flex-wrap">
                        <div>
                            <h3 class="font-editorial text-base font-bold text-[var(--ink-primary)]">Semua Paket yang Sesuai Filter</h3>
                            <p class="text-xs text-[var(--ink-secondary)] mt-0.5">Klik tombol "+ Bandingkan" pada 2 atau 3 paket untuk menyandingkan spesifikasinya secara langsung.</p>
                        </div>
                    </div>
                    <div class="table-scroll overflow-x-auto max-h-[460px]">
                        <table class="data-table w-full text-left border-collapse text-sm">
                            <thead class="sticky top-0 bg-[var(--accent-soft)] text-[var(--ink-primary)] border-b border-[var(--border-subtle)] text-xs z-10">
                                <tr>
                                    <th scope="col" class="px-4 py-3 font-bold text-center w-14">#</th>
                                    <th scope="col" class="px-4 py-3 font-bold">Paket &amp; Provider</th>
                                    <th scope="col" class="px-4 py-3 font-bold text-right">Harga/Bulan</th>
                                    <th scope="col" class="px-4 py-3 font-bold text-right">Kecepatan</th>
                                    <th scope="col" class="px-4 py-3 font-bold text-right">Biaya Pasang</th>
                                    <th scope="col" class="px-4 py-3 font-bold text-center">Kecocokan</th>
                                    <th scope="col" class="px-4 py-3 font-bold">Alasan Singkat</th>
                                    <th scope="col" class="px-4 py-3 font-bold text-center">Bandingkan</th>
                                </tr>
                            </thead>
                            <tbody id="portalTableBody" class="divide-y divide-[var(--border-subtle)] text-xs sm:text-sm"></tbody>
                        </table>
                    </div>
                </div>
            </div>
        </section>
    </main>

    <div id="compareDock" role="region" aria-label="Daftar paket yang akan dibandingkan" class="hidden fixed bottom-4 inset-x-4 z-40">
        <div class="max-w-5xl mx-auto rounded-xl bg-[var(--surface-rail)] text-[var(--ink-rail)] border border-[#2d4940] shadow-lg px-4 py-3 flex items-center justify-between gap-4 flex-wrap">
            <div class="flex items-center gap-2.5 flex-wrap min-w-0">
                <span id="compareDockTitle" class="font-editorial text-xs sm:text-sm font-bold text-white shrink-0">Bandingkan (0/3):</span>
                <div id="compareDockChips" class="flex items-center gap-2 flex-wrap"></div>
            </div>
            <div class="flex items-center gap-2 shrink-0">
                <button id="btnDockClear" type="button" class="inline-flex items-center justify-center min-h-11 px-3.5 rounded-lg border border-[#45685d] text-xs font-semibold text-[var(--ink-rail)] hover:bg-[#1f342e] transition">
                    Hapus Semua
                </button>
                <button id="btnDockOpen" type="button" class="inline-flex items-center justify-center min-h-11 px-4 rounded-lg bg-[var(--accent-focus-rail)] text-[#0d221c] text-xs sm:text-sm font-bold hover:bg-[#a6dfd0] disabled:opacity-50 transition">
                    Bandingkan Sekarang
                </button>
            </div>
        </div>
    </div>

    <div id="compareModal" role="dialog" aria-modal="true" aria-labelledby="compareModalTitle" class="hidden fixed inset-0 z-50 flex items-center justify-center p-4 bg-[#14231F]/65">
        <div class="bg-[var(--surface-card)] border border-[var(--border-subtle)] rounded-xl max-w-5xl w-full max-h-[88vh] flex flex-col overflow-hidden">
            <div class="px-5 py-4 border-b border-[var(--border-subtle)] flex items-center justify-between gap-4">
                <div>
                    <h2 id="compareModalTitle" class="font-editorial text-lg sm:text-xl font-extrabold text-[var(--ink-primary)]">Perbandingan Langsung Paket Pilihan Anda</h2>
                    <p class="text-xs text-[var(--ink-secondary)] mt-0.5">Nilai terbaik di setiap baris otomatis ditandai hijau agar Anda mudah memutuskan.</p>
                </div>
                <button id="btnCloseCompareModal" type="button" class="btn-secondary text-xs shrink-0" aria-label="Tutup jendela perbandingan">Tutup</button>
            </div>
            <div id="compareModalBody" class="p-5 overflow-auto flex-1"></div>
            <div class="px-5 py-3.5 border-t border-[var(--border-subtle)] bg-[var(--surface-canvas)] flex items-center justify-between gap-3 flex-wrap">
                <button id="btnModalClearCompare" type="button" class="btn-secondary text-xs">Kosongkan Pilihan</button>
                <button id="btnModalDoneCompare" type="button" class="btn-primary text-xs">Selesai Melihat</button>
            </div>
        </div>
    </div>

    <footer id="portalFooter" class="border-t border-[var(--border-subtle)] bg-[var(--surface-card)] px-4 sm:px-6 lg:px-8 py-5 text-xs text-[var(--ink-secondary)]">
        <div class="max-w-6xl mx-auto flex items-center justify-between gap-3 flex-wrap">
            <div>Pilih Internet Rumah. Panduan perbandingan 50 paket dari 10 provider ISP di Indonesia.</div>
            <a href="{{ auth()->check() ? route('admin.dashboard') : route('login') }}" class="font-semibold text-[var(--ink-secondary)] hover:text-[var(--accent)] underline underline-offset-4">Panel Admin</a>
        </div>
    </footer>
</body>
</html>
