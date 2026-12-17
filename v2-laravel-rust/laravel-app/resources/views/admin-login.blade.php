<!DOCTYPE html>
<html lang="id" class="h-full">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Masuk Panel Admin &amp; Analis SPK | Pemilihan Provider Internet</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
    @vite(['resources/css/app.css'])
</head>
<body class="min-h-full bg-[var(--surface-canvas)] text-[var(--ink-primary)] antialiased flex flex-col">
    <a href="#mainContent" class="skip-link">Lewati ke formulir masuk</a>

    <header class="bg-[var(--surface-card)] border-b border-[var(--border-subtle)] px-4 sm:px-6 py-3.5">
        <div class="max-w-3xl mx-auto flex items-center justify-between gap-3 flex-wrap">
            <a href="{{ route('user.portal') }}" class="flex items-center gap-3 min-h-11">
                <span class="w-9 h-9 rounded-lg bg-[var(--accent)] text-white font-num text-xs font-bold flex items-center justify-center shrink-0" aria-hidden="true">SPK</span>
                <span class="font-editorial text-sm font-bold text-[var(--ink-primary)]">Pilih Internet Rumah</span>
            </a>
            <a href="{{ route('user.portal') }}" class="btn-secondary text-xs">Kembali ke Portal User</a>
        </div>
    </header>

    <main id="mainContent" tabindex="-1" class="flex-1 flex items-center justify-center px-4 py-10">
        <div class="w-full max-w-md editorial-card border-t-4 border-t-[var(--accent)] p-6 sm:p-7 space-y-5">
            <div class="space-y-1.5">
                <p class="font-num text-xs font-bold text-[var(--accent)]">Akses Khusus Analis / Admin</p>
                <h1 class="text-2xl font-bold text-[var(--ink-primary)]">Masuk Panel Admin SPK</h1>
                <p class="text-xs sm:text-sm text-[var(--ink-secondary)] leading-relaxed">
                    Panel ini memuat kelola 50 data paket ISP, matriks perbandingan AHP 5&times;5, audit perhitungan manual SAW, serta simulasi sensitivitas.
                </p>
            </div>

            @if ($errors->any())
                <div role="alert" class="rounded-lg border border-[var(--danger)] bg-[var(--danger-soft)] p-3.5 text-xs sm:text-sm text-[var(--danger)] font-medium">
                    {{ $errors->first() }}
                </div>
            @endif

            <form method="POST" action="{{ route('admin.login.submit') }}" class="space-y-4">
                @csrf
                <div>
                    <label for="email" class="block text-xs font-semibold text-[var(--ink-primary)] mb-1">Email Admin</label>
                    <input id="email" name="email" type="email" value="{{ old('email', 'admin@spk.local') }}" required autocomplete="username" class="control-input w-full" />
                </div>
                <div>
                    <label for="password" class="block text-xs font-semibold text-[var(--ink-primary)] mb-1">Kata Sandi</label>
                    <input id="password" name="password" type="password" required autocomplete="current-password" placeholder="Masukkan kata sandi admin" class="control-input w-full" />
                </div>
                <div class="flex items-center gap-2">
                    <input id="remember" name="remember" type="checkbox" value="1" class="w-5 h-5 rounded border-[var(--border-control)] accent-[var(--accent)]" />
                    <label for="remember" class="text-xs sm:text-sm text-[var(--ink-secondary)]">Ingat sesi masuk di peramban ini</label>
                </div>
                <button type="submit" class="btn-primary w-full">Masuk ke Panel Admin</button>
            </form>

            <div class="rounded-lg bg-[var(--surface-subtle)] border border-[var(--border-subtle)] p-3.5 text-xs text-[var(--ink-secondary)] space-y-1">
                <div class="font-semibold text-[var(--ink-primary)]">Akun Demo Presentasi EAS:</div>
                <div class="font-num">Email: <strong class="text-[var(--ink-primary)]">admin@spk.local</strong></div>
                <div class="font-num">Sandi: <strong class="text-[var(--ink-primary)]">admin123</strong></div>
            </div>
        </div>
    </main>

    <footer class="border-t border-[var(--border-subtle)] bg-[var(--surface-card)] px-4 py-4 text-center text-xs text-[var(--ink-secondary)]">
        Sistem Pendukung Keputusan Pemilihan Provider Internet Rumah (Laravel 13 + Rust f64 + MySQL 8).
    </footer>
</body>
</html>
