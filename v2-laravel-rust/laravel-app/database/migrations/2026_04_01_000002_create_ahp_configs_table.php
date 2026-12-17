<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('ahp_configs', function (Blueprint $table) {
            $table->id();
            $table->string('config_key', 40)->unique()->default('active');
            $table->json('pairwise_matrix');
            $table->json('weights');
            $table->double('lambda_max');
            $table->double('ci');
            $table->double('ri');
            $table->double('cr');
            $table->boolean('is_consistent')->default(true);
            $table->text('reference')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('ahp_configs');
    }
};
