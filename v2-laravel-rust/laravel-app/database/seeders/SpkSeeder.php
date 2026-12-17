<?php

namespace Database\Seeders;

use App\Models\AhpConfig;
use App\Models\Alternative;
use App\Models\User;
use App\Services\RustMadmService;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\DB;
use RuntimeException;

class SpkSeeder extends Seeder
{
    public function run(): void
    {
        $this->seedAlternatives();
        $this->seedDefaultAhp();
        $this->seedAdminAccount();
    }

    public function seedAdminAccount(): User
    {
        return User::query()->updateOrCreate(
            ['email' => 'admin@spk.local'],
            [
                'name' => 'Analis SPK Admin',
                'password' => 'admin123',
            ]
        );
    }

    public function seedAlternatives(): int
    {
        $configured = env('SPK_SEED_CSV', '../../data/isp_alternatives.csv');
        $csvPath = str_starts_with($configured, '/')
            ? $configured
            : (realpath(base_path($configured)) ?: base_path($configured));

        if (! is_file($csvPath)) {
            throw new RuntimeException("File dataset CSV tidak ditemukan: {$csvPath}");
        }

        $handle = fopen($csvPath, 'r');
        if ($handle === false) {
            throw new RuntimeException("Gagal membuka file CSV: {$csvPath}");
        }

        $header = fgetcsv($handle);
        if (! $header) {
            fclose($handle);
            throw new RuntimeException('Header CSV kosong.');
        }
        $header = array_map(fn ($h) => trim((string) preg_replace('/^\xEF\xBB\xBF/', '', (string) $h)), $header);

        $rows = [];
        $now = now();
        while (($line = fgetcsv($handle)) !== false) {
            if (count($line) < count($header)) {
                continue;
            }
            $assoc = array_combine($header, array_slice($line, 0, count($header)));
            if (! $assoc || trim((string) ($assoc['kode'] ?? '')) === '') {
                continue;
            }
            $rows[] = [
                'kode' => strtoupper(trim((string) $assoc['kode'])),
                'nama_alternatif' => trim((string) $assoc['nama_alternatif']),
                'provider' => trim((string) $assoc['provider']),
                'c1_harga_bulanan' => (float) $assoc['c1_harga_bulanan'],
                'c2_area' => (float) $assoc['c2_area'],
                'c3_kecepatan' => (float) $assoc['c3_kecepatan'],
                'c4_tv_kabel' => (float) $assoc['c4_tv_kabel'],
                'c5_biaya_registrasi' => (float) $assoc['c5_biaya_registrasi'],
                'created_at' => $now,
                'updated_at' => $now,
            ];
        }
        fclose($handle);

        DB::transaction(function () use ($rows) {
            Alternative::query()->delete();
            Alternative::query()->insert($rows);
        });

        return count($rows);
    }

    public function seedDefaultAhp(): AhpConfig
    {
        $rust = app(RustMadmService::class);
        $res = $rust->defaultAhp()['data'];

        return AhpConfig::query()->updateOrCreate(
            ['config_key' => 'active'],
            [
                'pairwise_matrix' => $res['pairwise_matrix'],
                'weights' => $res['weights'],
                'lambda_max' => $res['lambda_max'],
                'ci' => $res['ci'],
                'ri' => $res['ri'],
                'cr' => $res['cr'],
                'is_consistent' => (bool) $res['is_consistent'],
                'reference' => $res['reference'] ?? null,
            ]
        );
    }
}
