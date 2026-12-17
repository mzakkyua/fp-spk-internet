# DESIGN.md: SPK Provider Internet Rumah (v2 Laravel + Rust)

## Design Read
Membaca antarmuka ini sebagai: instrumen analisis keputusan akademik (SPK MADM AHP + SAW) untuk mahasiswa, dosen penguji, dan pengambil keputusan rumah tangga, bergaya Editorial Riset dan Buku Besar Keputusan, dengan dial `ENERGY 2 / RHYTHM 2 / MOTION 1`.

## Dials
- **ENERGY 2 (Balanced):** Tenang dan berwibawa untuk pembacaan angka ilmiah dan proyektor ruang sidang, namun tetap tegas pada hasil rekomendasi utama (`#1 A50`).
- **RHYTHM 2 (Consistent with deliberate focal breaks):** Struktur buku besar analitis yang rapi, dibuka dengan blok putusan asimetris (Pemenang #1 dominan di kiri, pembanding Runner-Up #2 dan #3 bertumpuk ringkas di kanan, serta pita metrik terukur di bawahnya) alih-alih 4 kartu stat identik.
- **MOTION 1 (Calm):** Transisi hover, focus, dan active singkat tanpa animasi melayang, berdenyut, atau dekorasi bergerak terus-menerus; sepenuhnya berhenti saat `prefers-reduced-motion: reduce`.

## Palette (Terverifikasi WCAG AA, Maksimal 2 Inti Netral + 1 Aksen Tunggal)
```css
:root {
  /* Inti Netral Hangat (Editorial Riset) */
  --surface-canvas: #F7F6F2;
  --surface-card: #FFFFFF;
  --surface-subtle: #EFECE4;
  --surface-rail: #14231F;
  --ink-primary: #161E1B;
  --ink-secondary: #44524C;
  --ink-rail: #F2F5F3;
  --ink-rail-muted: #A7B8B1;
  --border-subtle: #D8D4C9;
  --border-control: #76857E;

  /* Aksen Tunggal (Senada Tabel Hijau Sage Laporan EAS) */
  --accent: #1E5245;
  --accent-hover: #163E34;
  --accent-rail-active: #246353;
  --accent-soft: #E6F0EC;
  --accent-focus-rail: #8AD1BC;

  /* Status Semantik (Hanya untuk kondisi error/warning nyata) */
  --danger: #991B1B;
  --danger-soft: #FEF2F2;
  --warn: #78350F;
  --warn-soft: #FEF3C7;
}
```

## Identity Motif & Visual Decisions (R-31: Alasan Satu Baris)
- **Warna:** Kanvas kertas hangat `#F7F6F2` dengan aksen tunggal hijau hutan `#1E5245` menyatukan tampilan web dengan palet tabel laporan EAS serta menghilangkan silau putih murni di proyektor.
- **Tipografi:** Judul `h1`/`h2` memakai serif editorial (`Georgia, 'Noto Serif', serif`) agar terbaca sebagai publikasi analisis keputusan, dipadukan sans sistem untuk kontrol harian dan monospace tabular (`tabular-nums`) khusus angka skor AHP/SAW agar kolom desimal sejajar sempurna.
- **Tata Letak:** Layar Dashboard menempatkan putusan `#1` sebagai titik fokus tunggal (kolom dominan) bersebelahan dengan penantang `#2/#3`, bukan 4 kotak metrik seragam (*Default Dashboard Shell*).
- **Motif Identitas:** Garis atas tegas `border-t-2 border-[var(--accent)]` dan angka indeks editorial (`01`, `02`, `03`) pada peringkat teratas serta tabel data tanpa gradien, tanpa glow, dan tanpa blur kaca.
- **Radius & Elevasi:** Skala radius terbatas (`4px` untuk chip status, `8px` untuk tombol/input, `12px` untuk panel utama, `0` kapsul pada strip status header), dengan bayangan hanya pada dialog modal agar lapisan fokus jelas.
- **Ikon:** Menggunakan ikon garis geometris sederhana bertanda `aria-hidden="true"` hanya pada navigasi utama dan tombol aksi penunjang, tanpa emoji atau ikon generik AI.
- **Spasi & Mobile:** Skala spasi kompak di ponsel dengan target sentuh minimal `44 x 44 px`, tombol menu berlabel `"Menu"`, dan transisi 3-state (ponsel 1 kolom -> tablet 2 kolom -> desktop penuh).
