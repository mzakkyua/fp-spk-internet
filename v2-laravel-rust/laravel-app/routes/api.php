<?php

use App\Http\Controllers\SpkApiController;
use Illuminate\Support\Facades\Route;

Route::get('/health', [SpkApiController::class, 'health']);
Route::post('/recommend', [SpkApiController::class, 'recommend']);

// Subsistem Manajemen Data (MySQL + CRUD + CSV)
Route::get('/alternatives', [SpkApiController::class, 'indexAlternatives']);
Route::post('/alternatives', [SpkApiController::class, 'storeAlternative']);
Route::get('/alternatives/export-csv', [SpkApiController::class, 'exportCsv']);
Route::post('/alternatives/import-csv', [SpkApiController::class, 'importCsv']);
Route::post('/alternatives/reset', [SpkApiController::class, 'resetAlternatives']);
Route::put('/alternatives/{kode}', [SpkApiController::class, 'updateAlternative']);
Route::delete('/alternatives/{kode}', [SpkApiController::class, 'destroyAlternative']);

// Subsistem Manajemen Model (Rust MADM Engine: AHP + SAW)
Route::get('/ahp', [SpkApiController::class, 'getAhp']);
Route::post('/ahp/preview', [SpkApiController::class, 'previewAhp']);
Route::put('/ahp', [SpkApiController::class, 'saveAhp']);
Route::post('/ahp/reset', [SpkApiController::class, 'resetAhp']);
Route::get('/saw', [SpkApiController::class, 'getSaw']);

// Evaluasi & Analisis Keputusan (Decision Analysis)
Route::post('/analysis/what-if', [SpkApiController::class, 'whatIf']);
Route::post('/analysis/sensitivity', [SpkApiController::class, 'sensitivity']);
Route::get('/analysis/scenarios', [SpkApiController::class, 'scenarios']);
Route::post('/analysis/goal-seeking', [SpkApiController::class, 'goalSeeking']);
