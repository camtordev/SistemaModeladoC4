<?php

use App\Http\Middleware\AdminAuthenticate;
use Illuminate\Support\Facades\Route;

Route::middleware(['auth', 'role:cocina'])->prefix('cocina')->group(function () {
    Route::get('/pedidos', fn () => 1);
    Route::middleware('can:admin')->group(function () {
        Route::get('/ajustes', fn () => 1);
    });
});
Route::group(['middleware' => ['web', AdminAuthenticate::class], 'prefix' => 'admin'], function () {});
Route::middleware(\App\Enums\Grupo::WEB->value)->group(base_path('routes/otro.php'));
