<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Alternative extends Model
{
    protected $fillable = [
        'kode',
        'nama_alternatif',
        'provider',
        'c1_harga_bulanan',
        'c2_area',
        'c3_kecepatan',
        'c4_tv_kabel',
        'c5_biaya_registrasi',
    ];

    protected $casts = [
        'c1_harga_bulanan' => 'float',
        'c2_area' => 'float',
        'c3_kecepatan' => 'float',
        'c4_tv_kabel' => 'float',
        'c5_biaya_registrasi' => 'float',
    ];

    public function toEnginePayload(): array
    {
        return [
            'kode' => $this->kode,
            'nama_alternatif' => $this->nama_alternatif,
            'provider' => $this->provider,
            'c1_harga_bulanan' => (float) $this->c1_harga_bulanan,
            'c2_area' => (float) $this->c2_area,
            'c3_kecepatan' => (float) $this->c3_kecepatan,
            'c4_tv_kabel' => (float) $this->c4_tv_kabel,
            'c5_biaya_registrasi' => (float) $this->c5_biaya_registrasi,
        ];
    }
}
