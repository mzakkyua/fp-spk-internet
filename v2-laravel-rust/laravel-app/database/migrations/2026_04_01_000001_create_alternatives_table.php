<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('alternatives', function (Blueprint $table) {
            $table->id();
            $table->string('kode', 20)->unique();
            $table->string('nama_alternatif', 160);
            $table->string('provider', 80)->index();
            $table->double('c1_harga_bulanan');
            $table->double('c2_area');
            $table->double('c3_kecepatan');
            $table->double('c4_tv_kabel');
            $table->double('c5_biaya_registrasi');
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('alternatives');
    }
};
