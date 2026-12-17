<?php

namespace App\Http\Controllers;

use App\Models\AhpConfig;
use App\Models\Alternative;
use App\Services\RustMadmService;
use Database\Seeders\SpkSeeder;
use DomainException;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Symfony\Component\HttpFoundation\StreamedResponse;

class SpkApiController extends Controller
{
    private const MIN_ALTERNATIVES = 45;

    public function __construct(private readonly RustMadmService $rust) {}

    private function loadAlternativesPayload(): array
    {
        return Alternative::query()
            ->orderBy('kode')
            ->get()
            ->map(fn (Alternative $a) => $a->toEnginePayload())
            ->all();
    }

    private function activeAhpConfig(): AhpConfig
    {
        $config = AhpConfig::query()->where('config_key', 'active')->first();
        if (! $config) {
            $config = app(SpkSeeder::class)->seedDefaultAhp();
        }
        return $config;
    }

    private function countWarning(int $total): ?string
    {
        if ($total < self::MIN_ALTERNATIVES) {
            return "Jumlah data alternatif saat ini ({$total}) kurang dari batas minimum rubrik EAS (" . self::MIN_ALTERNATIVES . ' alternatif). Tambahkan data atau klik Reset 50 Data Default.';
        }
        return null;
    }

    private function sanitizeCsvCell(string $val): string
    {
        if ($val !== '' && in_array($val[0], ['=', '+', '-', '@', "\t", "\r"], true)) {
            return "'" . $val;
        }
        return $val;
    }

    public function health(): JsonResponse
    {
        $total = Alternative::query()->count();
        return response()->json([
            'status' => 'ok',
            'stack' => 'Laravel 13 + Rust (f64) + MySQL 8 + Tailwind CSS v4',
            'rust_engine_ready' => $this->rust->isAvailable(),
            'total_alternatives' => $total,
            'warning' => $this->countWarning($total),
        ]);
    }

    /**
     * Endpoint rekomendasi bahasa manusia untuk pengguna umum (Portal /).
     * Seluruh perhitungan peringkat tetap dijalankan oleh Rust MADM Engine (SAW),
     * lalu diterjemahkan menjadi alasan praktis tanpa jargon rumus.
     */
    public function recommend(Request $request): JsonResponse
    {
        $data = $request->validate([
            'profile' => ['nullable', 'string', 'in:seimbang,hemat,kencang,keluarga,custom'],
            'priorities' => ['nullable', 'array'],
            'priorities.harga' => ['nullable', 'numeric', 'gte:0', 'lte:5'],
            'priorities.area' => ['nullable', 'numeric', 'gte:0', 'lte:5'],
            'priorities.kecepatan' => ['nullable', 'numeric', 'gte:0', 'lte:5'],
            'priorities.tv' => ['nullable', 'numeric', 'gte:0', 'lte:5'],
            'priorities.registrasi' => ['nullable', 'numeric', 'gte:0', 'lte:5'],
            'max_budget' => ['nullable', 'numeric', 'gt:0'],
            'min_speed' => ['nullable', 'numeric', 'gt:0'],
            'provider' => ['nullable', 'string', 'max:80'],
        ]);

        $alts = $this->loadAlternativesPayload();
        $config = $this->activeAhpConfig();
        $profile = $data['profile'] ?? 'seimbang';

        $profileMap = [
            'seimbang' => [
                'label' => 'Seimbang (Standar Rumah Tangga)',
                'summary' => 'Menyeimbangkan harga bulanan, luas jangkauan jaringan, dan kecepatan internet sesuai acuan standar.',
                'weights' => $config->weights,
            ],
            'hemat' => [
                'label' => 'Hemat Biaya & Anak Kos',
                'summary' => 'Mengutamakan tarif bulanan paling terjangkau dan biaya pemasangan awal yang ringan.',
                'weights' => [0.52, 0.15, 0.12, 0.03, 0.18],
            ],
            'kencang' => [
                'label' => 'Kerja Remote, Rapat Video & Gaming',
                'summary' => 'Mengutamakan kecepatan internet tinggi dengan jangkauan area yang andal.',
                'weights' => [0.18, 0.22, 0.48, 0.05, 0.07],
            ],
            'keluarga' => [
                'label' => 'Hiburan Keluarga & TV Kabel',
                'summary' => 'Mengutamakan kelengkapan layanan TV kabel dan cakupan wilayah luas untuk kebutuhan rumah tangga.',
                'weights' => [0.20, 0.25, 0.20, 0.30, 0.05],
            ],
        ];

        if ($profile === 'custom') {
            $p = $data['priorities'] ?? [];
            $raw = [
                (float) ($p['harga'] ?? 3),
                (float) ($p['area'] ?? 3),
                (float) ($p['kecepatan'] ?? 3),
                (float) ($p['tv'] ?? 1),
                (float) ($p['registrasi'] ?? 2),
            ];
            $sum = array_sum($raw);
            if ($sum <= 0) {
                return response()->json([
                    'message' => 'Pilih minimal satu prioritas kebutuhan dengan tingkat di atas 0.',
                ], 400);
            }
            $weights = array_map(fn ($v) => $v / $sum, $raw);
            $profileLabel = 'Preferensi Kustom Anda';
            $profileSummary = 'Peringkat disusun langsung sesuai tingkat kepentingan yang Anda atur sendiri.';
        } else {
            $selected = $profileMap[$profile];
            $weights = $selected['weights'];
            $profileLabel = $selected['label'];
            $profileSummary = $selected['summary'];
        }

        try {
            $sawRes = $this->rust->calculateSaw($alts, $weights);
        } catch (DomainException $e) {
            return response()->json(['message' => $e->getMessage()], 400);
        }

        $rankings = $sawRes['data']['rankings'];
        $maxBudget = isset($data['max_budget']) ? (float) $data['max_budget'] : null;
        $minSpeed = isset($data['min_speed']) ? (float) $data['min_speed'] : null;
        $providerFilter = isset($data['provider']) && $data['provider'] !== 'all'
            ? trim((string) $data['provider'])
            : null;

        $filtered = array_values(array_filter($rankings, function (array $item) use ($maxBudget, $minSpeed, $providerFilter) {
            if ($maxBudget !== null && $item['c1_harga_bulanan'] > $maxBudget) {
                return false;
            }
            if ($minSpeed !== null && $item['c3_kecepatan'] < $minSpeed) {
                return false;
            }
            if ($providerFilter !== null && strcasecmp($item['provider'], $providerFilter) !== 0) {
                return false;
            }
            return true;
        }));

        $recommendations = [];
        foreach ($filtered as $idx => $item) {
            $explain = $this->buildHumanExplanation($item, $weights);
            $recommendations[] = [
                'position' => $idx + 1,
                'kode' => $item['kode'],
                'nama_alternatif' => $item['nama_alternatif'],
                'provider' => $item['provider'],
                'harga_bulanan' => (float) $item['c1_harga_bulanan'],
                'area_skor' => (float) $item['c2_area'],
                'kecepatan_mbps' => (float) $item['c3_kecepatan'],
                'tv_skor' => (float) $item['c4_tv_kabel'],
                'biaya_registrasi' => (float) $item['c5_biaya_registrasi'],
                'match_percent' => (int) round(((float) $item['preference_score']) * 100),
                'headline_reason' => $explain['headline'],
                'reasons' => $explain['reasons'],
                'tradeoff_note' => $explain['tradeoff'],
            ];
        }

        $providers = collect($alts)->pluck('provider')->unique()->sort()->values()->all();

        return response()->json([
            'profile' => $profile,
            'profile_label' => $profileLabel,
            'profile_summary' => $profileSummary,
            'total_evaluated' => count($alts),
            'total_matched' => count($recommendations),
            'providers' => $providers,
            'recommendations' => $recommendations,
            'engine_ms' => $sawRes['engine_ms'],
        ]);
    }

    /**
     * Menerjemahkan kontribusi ternormalisasi dari Rust menjadi alasan praktis berbahasa Indonesia.
     */
    private function buildHumanExplanation(array $item, array $weights): array
    {
        $norm = $item['normalized_values'];
        $weighted = $item['weighted_values'];
        $rp = fn (float $v) => 'Rp ' . number_format((int) round($v), 0, ',', '.');

        $candidates = [
            'C1' => [
                'contrib' => (float) $weighted['C1'],
                'norm' => (float) $norm['C1'],
                'short' => 'harga bulanan hemat (' . $rp((float) $item['c1_harga_bulanan']) . '/bulan)',
                'detail' => $norm['C1'] >= 0.85
                    ? 'Tarif bulanan sangat terjangkau (' . $rp((float) $item['c1_harga_bulanan']) . '/bulan) dibanding mayoritas paket lain.'
                    : 'Tarif bulanan sebesar ' . $rp((float) $item['c1_harga_bulanan']) . '/bulan seimbang dengan spesifikasi yang didapat.',
            ],
            'C2' => [
                'contrib' => (float) $weighted['C2'],
                'norm' => (float) $norm['C2'],
                'short' => 'cakupan area luas (skor ' . (int) $item['c2_area'] . '/100)',
                'detail' => $norm['C2'] >= 0.88
                    ? 'Jangkauan wilayah termasuk sangat luas (skor cakupan ' . (int) $item['c2_area'] . ' dari 100).'
                    : 'Dukungan jangkauan area cukup baik (skor ' . (int) $item['c2_area'] . ' dari 100).',
            ],
            'C3' => [
                'contrib' => (float) $weighted['C3'],
                'norm' => (float) $norm['C3'],
                'short' => 'kecepatan tinggi (' . (int) $item['c3_kecepatan'] . ' Mbps)',
                'detail' => $norm['C3'] >= 0.80
                    ? 'Kecepatan ' . (int) $item['c3_kecepatan'] . ' Mbps sangat lega untuk kerja jarak jauh, rapat video, dan banyak perangkat.'
                    : 'Kecepatan ' . (int) $item['c3_kecepatan'] . ' Mbps memadai untuk kebutuhan browsing dan streaming harian.',
            ],
            'C4' => [
                'contrib' => (float) $weighted['C4'],
                'norm' => (float) $norm['C4'],
                'short' => 'dukungan TV kabel kuat (skor ' . (int) $item['c4_tv_kabel'] . '/100)',
                'detail' => $norm['C4'] >= 0.85
                    ? 'Pilihan layanan TV kabel tergolong lengkap untuk hiburan keluarga (skor ' . (int) $item['c4_tv_kabel'] . ' dari 100).'
                    : 'Tersedia opsi layanan TV kabel dengan skor ' . (int) $item['c4_tv_kabel'] . ' dari 100.',
            ],
            'C5' => [
                'contrib' => (float) $weighted['C5'],
                'norm' => (float) $norm['C5'],
                'short' => 'biaya pasang ringan (' . $rp((float) $item['c5_biaya_registrasi']) . ')',
                'detail' => $norm['C5'] >= 0.80
                    ? 'Biaya pemasangan awal sangat ringan (' . $rp((float) $item['c5_biaya_registrasi']) . '), membantu menekan pengeluaran bulan pertama.'
                    : 'Biaya pemasangan awal sebesar ' . $rp((float) $item['c5_biaya_registrasi']) . '.',
            ],
        ];

        // Urutkan keunggulan berdasarkan kontribusi nyata terbesar terhadap pilihan user
        uasort($candidates, fn ($a, $b) => $b['contrib'] <=> $a['contrib']);
        $topKeys = array_keys($candidates);
        $strong = array_values(array_filter($topKeys, fn ($k) => $candidates[$k]['norm'] >= 0.72));
        if (count($strong) < 2) {
            $strong = array_slice($topKeys, 0, 2);
        }

        $first = $candidates[$strong[0]]['short'];
        $second = $candidates[$strong[1]]['short'];
        $headline = "Cocok untuk kebutuhan Anda berkat {$first} serta {$second}.";

        $reasons = [];
        foreach (array_slice($strong, 0, 3) as $k) {
            $reasons[] = $candidates[$k]['detail'];
        }

        // Tambahkan 1 catatan kompromi yang jujur agar keputusan pengguna realistis
        $tradeoff = null;
        if ($item['c1_harga_bulanan'] >= 500000) {
            $tradeoff = 'Pertimbangan: tarif bulanannya (' . $rp((float) $item['c1_harga_bulanan']) . ') berada di kelas menengah ke atas, sepadan jika Anda memang butuh kecepatan tinggi.';
        } elseif ($item['c3_kecepatan'] <= 30) {
            $tradeoff = 'Pertimbangan: kecepatan ' . (int) $item['c3_kecepatan'] . ' Mbps paling pas untuk 1 sampai 3 perangkat pemakaian ringan hingga sedang.';
        } elseif ($item['c5_biaya_registrasi'] >= 300000) {
            $tradeoff = 'Pertimbangan: biaya pemasangan awal (' . $rp((float) $item['c5_biaya_registrasi']) . ') relatif lebih tinggi dibanding paket promo pasang murah.';
        } elseif ($item['c4_tv_kabel'] < 65) {
            $tradeoff = 'Pertimbangan: fitur TV kabelnya terbatas (skor ' . (int) $item['c4_tv_kabel'] . '/100), lebih cocok jika fokus utama Anda pada koneksi internet saja.';
        } else {
            $tradeoff = 'Pertimbangan: pastikan ketersediaan jaringan fiber ' . $item['provider'] . ' pada alamat rumah Anda sebelum mendaftar.';
        }

        return [
            'headline' => $headline,
            'reasons' => $reasons,
            'tradeoff' => $tradeoff,
        ];
    }

    // Subsistem Manajemen Data (CRUD, Import/Export CSV, Reset)

    public function indexAlternatives(): JsonResponse
    {
        $items = Alternative::query()->orderBy('kode')->get();
        $providers = $items->pluck('provider')->unique()->sort()->values();
        return response()->json([
            'total' => $items->count(),
            'min_required' => self::MIN_ALTERNATIVES,
            'warning' => $this->countWarning($items->count()),
            'providers' => $providers,
            'alternatives' => $items->map(fn (Alternative $a) => $a->toEnginePayload())->values(),
        ]);
    }

    public function storeAlternative(Request $request): JsonResponse
    {
        $data = $request->validate([
            'kode' => ['required', 'string', 'max:20', 'regex:/^[A-Za-z0-9_-]{1,20}$/'],
            'nama_alternatif' => ['required', 'string', 'max:160'],
            'provider' => ['required', 'string', 'max:80'],
            'c1_harga_bulanan' => ['required', 'numeric', 'gt:0'],
            'c2_area' => ['required', 'numeric', 'gte:1', 'lte:100'],
            'c3_kecepatan' => ['required', 'numeric', 'gt:0'],
            'c4_tv_kabel' => ['required', 'numeric', 'gte:1', 'lte:100'],
            'c5_biaya_registrasi' => ['required', 'numeric', 'gt:0'],
        ]);

        $data['kode'] = strtoupper(trim($data['kode']));
        $data['nama_alternatif'] = trim($data['nama_alternatif']);
        $data['provider'] = trim($data['provider']);

        if (Alternative::query()->where('kode', $data['kode'])->exists()) {
            return response()->json([
                'message' => "Kode alternatif '{$data['kode']}' sudah terdaftar.",
            ], 400);
        }

        $alt = Alternative::query()->create($data);
        return response()->json([
            'message' => "Alternatif {$alt->kode} berhasil ditambahkan.",
            'alternative' => $alt->toEnginePayload(),
        ], 201);
    }

    public function updateAlternative(Request $request, string $kode): JsonResponse
    {
        $normKode = strtoupper(trim($kode));
        $alt = Alternative::query()->where('kode', $normKode)->first();
        if (! $alt) {
            return response()->json(['message' => "Alternatif '{$normKode}' tidak ditemukan."], 404);
        }

        $data = $request->validate([
            'nama_alternatif' => ['required', 'string', 'max:160'],
            'provider' => ['required', 'string', 'max:80'],
            'c1_harga_bulanan' => ['required', 'numeric', 'gt:0'],
            'c2_area' => ['required', 'numeric', 'gte:1', 'lte:100'],
            'c3_kecepatan' => ['required', 'numeric', 'gt:0'],
            'c4_tv_kabel' => ['required', 'numeric', 'gte:1', 'lte:100'],
            'c5_biaya_registrasi' => ['required', 'numeric', 'gt:0'],
        ]);

        $alt->update([
            'nama_alternatif' => trim($data['nama_alternatif']),
            'provider' => trim($data['provider']),
            'c1_harga_bulanan' => (float) $data['c1_harga_bulanan'],
            'c2_area' => (float) $data['c2_area'],
            'c3_kecepatan' => (float) $data['c3_kecepatan'],
            'c4_tv_kabel' => (float) $data['c4_tv_kabel'],
            'c5_biaya_registrasi' => (float) $data['c5_biaya_registrasi'],
        ]);

        return response()->json([
            'message' => "Alternatif {$alt->kode} berhasil diperbarui.",
            'alternative' => $alt->toEnginePayload(),
        ]);
    }

    public function destroyAlternative(string $kode): JsonResponse
    {
        $normKode = strtoupper(trim($kode));
        $alt = Alternative::query()->where('kode', $normKode)->first();
        if (! $alt) {
            return response()->json(['message' => "Alternatif '{$normKode}' tidak ditemukan."], 404);
        }

        if (Alternative::query()->count() <= 2) {
            return response()->json([
                'message' => 'Minimal 2 alternatif harus tersisa agar perhitungan SAW tetap dapat dijalankan.',
            ], 400);
        }

        $alt->delete();
        $total = Alternative::query()->count();

        return response()->json([
            'message' => "Alternatif {$normKode} berhasil dihapus.",
            'total' => $total,
            'warning' => $this->countWarning($total),
        ]);
    }

    public function exportCsv(): StreamedResponse
    {
        $items = Alternative::query()->orderBy('kode')->get();
        $headers = [
            'Content-Type' => 'text/csv; charset=UTF-8',
            'Content-Disposition' => 'attachment; filename="isp_alternatives_v2.csv"',
        ];

        return response()->stream(function () use ($items) {
            $out = fopen('php://output', 'w');
            fputcsv($out, [
                'kode', 'nama_alternatif', 'provider',
                'c1_harga_bulanan', 'c2_area', 'c3_kecepatan', 'c4_tv_kabel', 'c5_biaya_registrasi',
            ]);
            foreach ($items as $item) {
                fputcsv($out, [
                    $this->sanitizeCsvCell($item->kode),
                    $this->sanitizeCsvCell($item->nama_alternatif),
                    $this->sanitizeCsvCell($item->provider),
                    $item->c1_harga_bulanan,
                    $item->c2_area,
                    $item->c3_kecepatan,
                    $item->c4_tv_kabel,
                    $item->c5_biaya_registrasi,
                ]);
            }
            fclose($out);
        }, 200, $headers);
    }

    public function importCsv(Request $request): JsonResponse
    {
        $request->validate([
            'file' => ['required', 'file', 'mimes:csv,txt', 'max:2048'],
        ]);

        $path = $request->file('file')->getRealPath();
        $handle = fopen($path, 'r');
        if ($handle === false) {
            return response()->json(['message' => 'Gagal membaca file CSV yang diunggah.'], 400);
        }

        $header = fgetcsv($handle);
        if (! $header) {
            fclose($handle);
            return response()->json(['message' => 'File CSV kosong atau header tidak ditemukan.'], 400);
        }
        $header = array_map(fn ($h) => trim((string) preg_replace('/^\xEF\xBB\xBF/', '', (string) $h)), $header);
        $requiredCols = [
            'kode', 'nama_alternatif', 'provider',
            'c1_harga_bulanan', 'c2_area', 'c3_kecepatan', 'c4_tv_kabel', 'c5_biaya_registrasi',
        ];
        foreach ($requiredCols as $col) {
            if (! in_array($col, $header, true)) {
                fclose($handle);
                return response()->json(['message' => "Kolom wajib '{$col}' tidak ditemukan di header CSV."], 400);
            }
        }

        $parsed = [];
        $now = now();
        while (($line = fgetcsv($handle)) !== false) {
            if (count($line) < count($header)) {
                continue;
            }
            $assoc = array_combine($header, array_slice($line, 0, count($header)));
            if (! $assoc || trim((string) $assoc['kode']) === '') {
                continue;
            }
            $parsed[] = [
                'kode' => strtoupper(trim((string) $assoc['kode'])),
                'nama_alternatif' => trim((string) $assoc['nama_alternatif']),
                'provider' => trim((string) $assoc['provider']),
                'c1_harga_bulanan' => (float) $assoc['c1_harga_bulanan'],
                'c2_area' => (float) $assoc['c2_area'],
                'c3_kecepatan' => (float) $assoc['c3_kecepatan'],
                'c4_tv_kabel' => (float) $assoc['c4_tv_kabel'],
                'c5_biaya_registrasi' => (float) $assoc['c5_biaya_registrasi'],
            ];
        }
        fclose($handle);

        try {
            // Validasi penuh seluruh baris lewat Rust Engine sebelum menyentuh MySQL!
            $this->rust->calculateSaw($parsed, $this->activeAhpConfig()->weights);
        } catch (DomainException $e) {
            return response()->json(['message' => $e->getMessage()], 400);
        }

        DB::transaction(function () use ($parsed, $now) {
            Alternative::query()->delete();
            $insertRows = array_map(fn ($r) => [...$r, 'created_at' => $now, 'updated_at' => $now], $parsed);
            Alternative::query()->insert($insertRows);
        });

        $total = count($parsed);
        return response()->json([
            'message' => "Berhasil mengimpor {$total} data alternatif dari CSV.",
            'total' => $total,
            'warning' => $this->countWarning($total),
        ]);
    }

    public function resetAlternatives(): JsonResponse
    {
        $count = app(SpkSeeder::class)->seedAlternatives();
        return response()->json([
            'message' => "Dataset berhasil dikembalikan ke {$count} paket ISP bawaan.",
            'total' => $count,
        ]);
    }

    // Subsistem Manajemen Model (AHP dan SAW via Rust Engine)

    public function getAhp(): JsonResponse
    {
        $config = $this->activeAhpConfig();
        $res = $this->rust->calculateAhp($config->pairwise_matrix);
        return response()->json([
            ...$res['data'],
            'engine_ms' => $res['engine_ms'],
            'updated_at' => $config->updated_at?->toIso8601String(),
        ]);
    }

    public function previewAhp(Request $request): JsonResponse
    {
        $data = $request->validate([
            'pairwise_matrix' => ['required', 'array', 'size:5'],
            'pairwise_matrix.*' => ['required', 'array', 'size:5'],
            'pairwise_matrix.*.*' => ['required', 'numeric', 'gt:0'],
        ]);

        try {
            $matrix = array_map(
                fn ($row) => array_map('floatval', $row),
                $data['pairwise_matrix']
            );
            $res = $this->rust->calculateAhp($matrix);
            return response()->json([
                ...$res['data'],
                'engine_ms' => $res['engine_ms'],
            ]);
        } catch (DomainException $e) {
            return response()->json(['message' => $e->getMessage()], 400);
        }
    }

    public function saveAhp(Request $request): JsonResponse
    {
        $data = $request->validate([
            'pairwise_matrix' => ['required', 'array', 'size:5'],
            'pairwise_matrix.*' => ['required', 'array', 'size:5'],
            'pairwise_matrix.*.*' => ['required', 'numeric', 'gt:0'],
        ]);

        try {
            $matrix = array_map(
                fn ($row) => array_map('floatval', $row),
                $data['pairwise_matrix']
            );
            $res = $this->rust->calculateAhp($matrix);
            $ahp = $res['data'];

            if (! ($ahp['is_consistent'] ?? false)) {
                return response()->json([
                    'message' => $ahp['message'] ?? 'Matriks AHP tidak konsisten (CR > 0.10). Penyimpanan ditolak.',
                    'ahp' => $ahp,
                    'engine_ms' => $res['engine_ms'],
                ], 400);
            }

            AhpConfig::query()->updateOrCreate(
                ['config_key' => 'active'],
                [
                    'pairwise_matrix' => $ahp['pairwise_matrix'],
                    'weights' => $ahp['weights'],
                    'lambda_max' => $ahp['lambda_max'],
                    'ci' => $ahp['ci'],
                    'ri' => $ahp['ri'],
                    'cr' => $ahp['cr'],
                    'is_consistent' => true,
                    'reference' => $ahp['reference'] ?? null,
                ]
            );

            return response()->json([
                'message' => 'Bobot prioritas AHP konsisten berhasil disimpan ke MySQL.',
                ...$ahp,
                'engine_ms' => $res['engine_ms'],
            ]);
        } catch (DomainException $e) {
            return response()->json(['message' => $e->getMessage()], 400);
        }
    }

    public function resetAhp(): JsonResponse
    {
        $config = app(SpkSeeder::class)->seedDefaultAhp();
        $res = $this->rust->calculateAhp($config->pairwise_matrix);
        return response()->json([
            'message' => 'Matriks AHP berhasil dikembalikan ke Tabel 2 Siregar & Wulandari (2021).',
            ...$res['data'],
            'engine_ms' => $res['engine_ms'],
        ]);
    }

    public function getSaw(): JsonResponse
    {
        $alts = $this->loadAlternativesPayload();
        $config = $this->activeAhpConfig();

        try {
            $ahpRes = $this->rust->calculateAhp($config->pairwise_matrix);
            $sawRes = $this->rust->calculateSaw($alts, $config->weights);
            return response()->json([
                'ahp' => $ahpRes['data'],
                'saw' => $sawRes['data'],
                'total_alternatives' => count($alts),
                'warning' => $this->countWarning(count($alts)),
                'engine_ms' => round($ahpRes['engine_ms'] + $sawRes['engine_ms'], 2),
            ]);
        } catch (DomainException $e) {
            return response()->json(['message' => $e->getMessage()], 400);
        }
    }

    // Evaluasi dan Analisis Keputusan (What-If, Sensitivity, Scenarios, Goal Seek)

    public function whatIf(Request $request): JsonResponse
    {
        $data = $request->validate([
            'target_kode' => ['required', 'string', 'max:20'],
            'changes' => ['required', 'array', 'min:1'],
            'changes.*' => ['required', 'numeric', 'gt:0'],
        ]);

        $alts = $this->loadAlternativesPayload();
        $config = $this->activeAhpConfig();
        $changes = array_map('floatval', $data['changes']);

        try {
            $res = $this->rust->runWhatIf(
                $alts,
                $config->weights,
                strtoupper(trim($data['target_kode'])),
                $changes
            );
            return response()->json([
                ...$res['data'],
                'engine_ms' => $res['engine_ms'],
            ]);
        } catch (DomainException $e) {
            return response()->json(['message' => $e->getMessage()], 400);
        }
    }

    public function sensitivity(Request $request): JsonResponse
    {
        $data = $request->validate([
            'scenario_key' => ['nullable', 'string', 'max:40'],
            'custom_weights' => ['nullable', 'array', 'size:5'],
            'custom_weights.*' => ['numeric', 'gte:0'],
        ]);

        $alts = $this->loadAlternativesPayload();
        $config = $this->activeAhpConfig();
        $custom = isset($data['custom_weights'])
            ? array_map('floatval', $data['custom_weights'])
            : null;

        try {
            $res = $this->rust->runSensitivity(
                $alts,
                $config->weights,
                $data['scenario_key'] ?? null,
                $custom
            );
            return response()->json([
                ...$res['data'],
                'engine_ms' => $res['engine_ms'],
            ]);
        } catch (DomainException $e) {
            return response()->json(['message' => $e->getMessage()], 400);
        }
    }

    public function scenarios(): JsonResponse
    {
        $alts = $this->loadAlternativesPayload();
        $config = $this->activeAhpConfig();

        try {
            $res = $this->rust->runAllScenarios($alts, $config->weights);
            return response()->json([
                'scenarios' => $res['data'],
                'engine_ms' => $res['engine_ms'],
            ]);
        } catch (DomainException $e) {
            return response()->json(['message' => $e->getMessage()], 400);
        }
    }

    public function goalSeeking(Request $request): JsonResponse
    {
        $data = $request->validate([
            'target_kode' => ['nullable', 'string', 'max:20'],
            'rival_kode' => ['nullable', 'string', 'max:20'],
            'criterion_field' => ['required', 'string', 'max:40'],
            'win_margin' => ['nullable', 'numeric', 'gt:0'],
        ]);

        $alts = $this->loadAlternativesPayload();
        $config = $this->activeAhpConfig();

        try {
            $res = $this->rust->runGoalSeeking(
                $alts,
                $config->weights,
                isset($data['target_kode']) ? strtoupper(trim($data['target_kode'])) : null,
                isset($data['rival_kode']) ? strtoupper(trim($data['rival_kode'])) : null,
                $data['criterion_field'],
                (float) ($data['win_margin'] ?? 0.0001)
            );
            return response()->json([
                ...$res['data'],
                'engine_ms' => $res['engine_ms'],
            ]);
        } catch (DomainException $e) {
            return response()->json(['message' => $e->getMessage()], 400);
        }
    }
}
