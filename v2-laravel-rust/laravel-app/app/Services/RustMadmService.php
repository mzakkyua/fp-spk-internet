<?php

namespace App\Services;

use DomainException;
use Illuminate\Support\Facades\Process;
use RuntimeException;

/**
 * Subsistem Manajemen Model Bridge — Laravel -> Rust MADM Engine (f64).
 * Mengirim payload JSON via stdin ke binary native Rust dan menerima hasil deterministik.
 */
class RustMadmService
{
    private string $binaryPath;

    public function __construct()
    {
        $configured = env('RUST_MADM_BINARY', '../rust-engine/target/release/spk-madm-engine');
        $this->binaryPath = str_starts_with($configured, '/')
            ? $configured
            : (realpath(base_path($configured)) ?: base_path($configured));
    }

    public function binaryPath(): string
    {
        return $this->binaryPath;
    }

    public function isAvailable(): bool
    {
        return is_file($this->binaryPath) && is_executable($this->binaryPath);
    }

    /**
     * @return array{data: array<string, mixed>, engine_ms: float}
     */
    public function execute(array $payload): array
    {
        if (! $this->isAvailable()) {
            throw new RuntimeException(
                "Binary Rust MADM Engine tidak ditemukan atau tidak executable di: {$this->binaryPath}"
            );
        }

        $json = json_encode($payload, JSON_UNESCAPED_UNICODE | JSON_PRESERVE_ZERO_FRACTION);
        if ($json === false) {
            throw new RuntimeException('Gagal mengenkode payload JSON ke Rust Engine.');
        }

        $start = hrtime(true);
        $result = Process::timeout(10)
            ->input($json)
            ->run([$this->binaryPath]);
        $elapsedMs = round((hrtime(true) - $start) / 1_000_000, 2);

        $stdout = trim($result->output());
        $decoded = json_decode($stdout, true);

        if (! is_array($decoded)) {
            $err = trim($result->errorOutput()) ?: $stdout;
            throw new RuntimeException("Respons Rust Engine tidak valid: {$err}");
        }

        if (($decoded['ok'] ?? false) !== true) {
            throw new DomainException((string) ($decoded['error'] ?? 'Kesalahan perhitungan MADM pada Rust Engine.'));
        }

        return [
            'data' => $decoded['data'],
            'engine_ms' => $elapsedMs,
        ];
    }

    public function defaultAhp(): array
    {
        return $this->execute(['command' => 'default_ahp']);
    }

    public function calculateAhp(array $pairwiseMatrix): array
    {
        return $this->execute([
            'command' => 'ahp',
            'pairwise_matrix' => $pairwiseMatrix,
            'expected_n' => 5,
        ]);
    }

    public function calculateSaw(array $alternatives, ?array $weights = null): array
    {
        return $this->execute([
            'command' => 'saw',
            'alternatives' => $alternatives,
            'weights' => $weights,
        ]);
    }

    public function runWhatIf(array $alternatives, ?array $weights, string $targetKode, array $changes): array
    {
        return $this->execute([
            'command' => 'what_if',
            'alternatives' => $alternatives,
            'weights' => $weights,
            'target_kode' => $targetKode,
            'changes' => $changes,
        ]);
    }

    public function runSensitivity(
        array $alternatives,
        ?array $baselineWeights,
        ?string $scenarioKey = null,
        ?array $customWeights = null
    ): array {
        return $this->execute([
            'command' => 'sensitivity',
            'alternatives' => $alternatives,
            'baseline_weights' => $baselineWeights,
            'scenario_key' => $scenarioKey,
            'custom_weights' => $customWeights,
        ]);
    }

    public function runAllScenarios(array $alternatives, ?array $baselineWeights): array
    {
        return $this->execute([
            'command' => 'scenarios',
            'alternatives' => $alternatives,
            'baseline_weights' => $baselineWeights,
        ]);
    }

    public function runGoalSeeking(
        array $alternatives,
        ?array $weights,
        ?string $targetKode,
        ?string $rivalKode,
        string $criterionField,
        float $winMargin = 0.0001
    ): array {
        return $this->execute([
            'command' => 'goal_seeking',
            'alternatives' => $alternatives,
            'weights' => $weights,
            'target_kode' => $targetKode,
            'rival_kode' => $rivalKode,
            'criterion_field' => $criterionField,
            'win_margin' => $winMargin,
        ]);
    }
}
