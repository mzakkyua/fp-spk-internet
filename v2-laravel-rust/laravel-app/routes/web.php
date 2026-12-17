<?php

use App\Http\Controllers\AdminAuthController;
use Illuminate\Support\Facades\Route;

// Portal pengguna umum (pencarian rekomendasi tanpa jargon perhitungan)
Route::get('/', function () {
    return view('user-portal');
})->name('user.portal');

// Autentikasi dan panel analis / admin SPK (audit AHP, SAW, CRUD, dan simulasi)
Route::get('/admin/login', [AdminAuthController::class, 'showLogin'])->name('login');
Route::post('/admin/login', [AdminAuthController::class, 'login'])->name('admin.login.submit');
Route::post('/admin/logout', [AdminAuthController::class, 'logout'])->name('admin.logout');

Route::get('/admin', function () {
    return view('spk');
})->middleware('auth')->name('admin.dashboard');
