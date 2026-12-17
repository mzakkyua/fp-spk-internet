<?php

namespace Tests\Feature;

use Database\Seeders\SpkSeeder;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class SpkApiTest extends TestCase
{
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();
        $this->seed(SpkSeeder::class);
    }

    public function test_health_and_seeded_50_alternatives(): void
    {
        $res = $this->getJson('/api/health');
        $res->assertOk()
            ->assertJsonPath('status', 'ok')
            ->assertJsonPath('rust_engine_ready', true)
            ->assertJsonPath('total_alternatives', 50);
    }

    public function test_ahp_and_saw_golden_oracle_parity_4_decimals(): void
    {
        $res = $this->getJson('/api/saw');
        $res->assertOk();
        $ahp = $res->json('ahp');
        $saw = $res->json('saw');

        $this->assertTrue($ahp['is_consistent']);
        $this->assertEqualsWithDelta(0.0631, $ahp['cr'], 0.0001);
        $this->assertEqualsWithDelta(5.2825, $ahp['lambda_max'], 0.0001);

        $this->assertSame('A50', $saw['rankings'][0]['kode']);
        $this->assertEqualsWithDelta(0.6977, $saw['rankings'][0]['preference_score'], 0.0001);
        $this->assertSame('A31', $saw['rankings'][1]['kode']);
        $this->assertEqualsWithDelta(0.6761, $saw['rankings'][1]['preference_score'], 0.0001);
        $this->assertSame('A06', $saw['rankings'][2]['kode']);
        $this->assertEqualsWithDelta(0.6698, $saw['rankings'][2]['preference_score'], 0.0001);
    }

    public function test_inconsistent_ahp_matrix_is_rejected_with_http_400(): void
    {
        $badMatrix = [
            [1, 7, 0.2, 5, 3],
            [1 / 7, 1, 9, 1 / 3, 5],
            [5, 1 / 9, 1, 7, 0.2],
            [0.2, 3, 1 / 7, 1, 9],
            [1 / 3, 0.2, 5, 1 / 9, 1],
        ];

        $res = $this->putJson('/api/ahp', ['pairwise_matrix' => $badMatrix]);
        $res->assertStatus(400);
        $this->assertFalse($res->json('ahp.is_consistent'));
        $this->assertGreaterThan(0.10, $res->json('ahp.cr'));
    }

    public function test_crud_and_csv_export(): void
    {
        $create = $this->postJson('/api/alternatives', [
            'kode' => 'A51',
            'nama_alternatif' => 'Test Fiber 200 Mbps',
            'provider' => 'Biznet',
            'c1_harga_bulanan' => 350000,
            'c2_area' => 85,
            'c3_kecepatan' => 200,
            'c4_tv_kabel' => 80,
            'c5_biaya_registrasi' => 100000,
        ]);
        $create->assertCreated()->assertJsonPath('alternative.kode', 'A51');

        $update = $this->putJson('/api/alternatives/A51', [
            'nama_alternatif' => 'Test Fiber 250 Mbps',
            'provider' => 'Biznet',
            'c1_harga_bulanan' => 340000,
            'c2_area' => 88,
            'c3_kecepatan' => 250,
            'c4_tv_kabel' => 82,
            'c5_biaya_registrasi' => 100000,
        ]);
        $update->assertOk()->assertJsonPath('alternative.c3_kecepatan', 250);

        $delete = $this->deleteJson('/api/alternatives/A51');
        $delete->assertOk()->assertJsonPath('total', 50);

        $csv = $this->get('/api/alternatives/export-csv');
        $csv->assertOk();
        $this->assertStringContainsString('A50', $csv->streamedContent());
    }

    public function test_decision_analysis_endpoints_match_golden_oracle(): void
    {
        // Sensitivity: Hemat Biaya -> A31 #1 (Rank Reversal)
        $sens = $this->postJson('/api/analysis/sensitivity', ['scenario_key' => 'hemat_biaya']);
        $sens->assertOk()
            ->assertJsonPath('rank_reversal_top1', true)
            ->assertJsonPath('top_1_scenario.kode', 'A31');
        $this->assertEqualsWithDelta(0.7182, $sens->json('top_1_scenario.preference_score'), 0.0001);
        $this->assertEqualsWithDelta(0.5365, $sens->json('spearman.rho'), 0.0001);

        // What-If: Promo A31 -> #2 to #1 (0.7407)
        $wi = $this->postJson('/api/analysis/what-if', [
            'target_kode' => 'A31',
            'changes' => [
                'c1_harga_bulanan' => 197000,
                'c5_biaya_registrasi' => 50000,
            ],
        ]);
        $wi->assertOk()
            ->assertJsonPath('before.rank', 2)
            ->assertJsonPath('after.rank', 1);
        $this->assertEqualsWithDelta(0.7407, $wi->json('after.preference_score'), 0.0001);

        // Goal Seeking: A31 vs A50 on C1 -> Rp 181.300
        $gs = $this->postJson('/api/analysis/goal-seeking', [
            'target_kode' => 'A31',
            'rival_kode' => 'A50',
            'criterion_field' => 'c1_harga_bulanan',
        ]);
        $gs->assertOk()
            ->assertJsonPath('feasible', true)
            ->assertJsonPath('verification.overtook_rival', true);
        $this->assertEqualsWithDelta(181300.0, $gs->json('recommended_value'), 1.0);
    }

    public function test_public_user_portal_renders_clean_consumer_view(): void
    {
        $res = $this->get('/');
        $res->assertOk();
        $html = $res->getContent();
        $this->assertStringContainsString('Pilih Internet Rumah', $html);
        $this->assertStringContainsString('Masuk Panel Admin', $html);
        $this->assertStringContainsString('Bricolage+Grotesque', $html);
        $this->assertStringContainsString('Plus+Jakarta+Sans', $html);
        $this->assertStringNotContainsString('Tanpa istilah rumit', $html);
        $this->assertStringNotContainsString('mesin Rust f64', $html);
        $this->assertStringNotContainsString('cdn.jsdelivr.net', $html);
        $this->assertStringNotContainsString('cdn.tailwindcss.com', $html);
    }

    public function test_public_recommend_api_presets_custom_and_filters(): void
    {
        $seimbang = $this->postJson('/api/recommend', ['profile' => 'seimbang']);
        $seimbang->assertOk()
            ->assertJsonPath('total_evaluated', 50)
            ->assertJsonPath('total_matched', 50)
            ->assertJsonPath('recommendations.0.kode', 'A50');
        $this->assertNotEmpty($seimbang->json('recommendations.0.headline_reason'));
        $this->assertNotEmpty($seimbang->json('recommendations.0.reasons'));
        $this->assertNotEmpty($seimbang->json('recommendations.0.tradeoff_note'));

        $hemat = $this->postJson('/api/recommend', ['profile' => 'hemat']);
        $hemat->assertOk()
            ->assertJsonPath('recommendations.0.kode', 'A31');

        $filtered = $this->postJson('/api/recommend', [
            'profile' => 'seimbang',
            'max_budget' => 260000,
        ]);
        $filtered->assertOk();
        $items = $filtered->json('recommendations');
        $this->assertGreaterThan(0, count($items));
        foreach ($items as $item) {
            $this->assertLessThanOrEqual(260000, $item['harga_bulanan']);
        }

        $custom = $this->postJson('/api/recommend', [
            'profile' => 'custom',
            'priorities' => [
                'harga' => 5,
                'area' => 2,
                'kecepatan' => 1,
                'tv' => 0,
                'registrasi' => 4,
            ],
        ]);
        $custom->assertOk()->assertJsonPath('profile', 'custom');

        $zeroCustom = $this->postJson('/api/recommend', [
            'profile' => 'custom',
            'priorities' => [
                'harga' => 0,
                'area' => 0,
                'kecepatan' => 0,
                'tv' => 0,
                'registrasi' => 0,
            ],
        ]);
        $zeroCustom->assertStatus(400);
    }

    public function test_admin_portal_requires_login_and_authenticates(): void
    {
        $guest = $this->get('/admin');
        $guest->assertRedirect('/admin/login');

        $loginPage = $this->get('/admin/login');
        $loginPage->assertOk();
        $this->assertStringContainsString('Masuk Panel Admin SPK', $loginPage->getContent());

        $badLogin = $this->post('/admin/login', [
            'email' => 'admin@spk.local',
            'password' => 'salah-password',
        ]);
        $badLogin->assertSessionHasErrors('email');

        $goodLogin = $this->post('/admin/login', [
            'email' => 'admin@spk.local',
            'password' => 'admin123',
        ]);
        $goodLogin->assertRedirect('/admin');

        $adminPage = $this->get('/admin');
        $adminPage->assertOk();
        $html = $adminPage->getContent();
        $this->assertStringContainsString('Dashboard &amp; Rekomendasi ISP', $html);
        $this->assertStringContainsString('Portal User', $html);
        $this->assertStringNotContainsString('cdn.jsdelivr.net', $html);

        $logout = $this->post('/admin/logout');
        $logout->assertRedirect('/');

        $this->get('/admin')->assertRedirect('/admin/login');
    }
}
