<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class AhpConfig extends Model
{
    protected $fillable = [
        'config_key',
        'pairwise_matrix',
        'weights',
        'lambda_max',
        'ci',
        'ri',
        'cr',
        'is_consistent',
        'reference',
    ];

    protected $casts = [
        'pairwise_matrix' => 'array',
        'weights' => 'array',
        'lambda_max' => 'float',
        'ci' => 'float',
        'ri' => 'float',
        'cr' => 'float',
        'is_consistent' => 'boolean',
    ];
}
