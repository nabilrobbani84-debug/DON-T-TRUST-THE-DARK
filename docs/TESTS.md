# Laporan uji

> Uji setelah peningkatan lingkungan (13 area) ada di [Documentation/Environment_Final_Report.md](../Documentation/Environment_Final_Report.md) dan [Performance_Report.md](../Documentation/Performance_Report.md). Tabel di bawah adalah uji versi pertama (enam area).

Semua angka di bawah berasal dari uji yang dijalankan di lingkungan ini. Browsernya Chromium dengan **render perangkat lunak, tanpa GPU**.

| Uji | Perintah | Hasil |
|---|---|---|
| Aturan permainan | `node --test tests/sim.test.mjs` | 13 dari 13 lulus, termasuk 400 kode peta tanpa jalan buntu, keenam akhir cerita, dan snapshot rusak |
| Permainan otomatis, langsung ke tujuan | `SEEDS=14 FROM=1 node tests/play.test.mjs` | 14 dari 14 selesai: 12 Lolos, 2 Kenyataan palsu |
| Permainan otomatis, menjelajah | `TOUR=1 SEEDS=8 FROM=100 node tests/play.test.mjs` | 8 dari 8 selesai: semuanya Lolos |
| Pertandingan penuh di halaman asli | `node tests/browser-play.cjs 77` (dan 1201) | Selesai tanpa galat: 77 Lolos, 1201 Pengkhianatan |
| Dua pemain, jeda 60 ms, 10% pesan hilang | `node tests/coop.cjs` | Lulus: peta sama, pintu, panggilan, permintaan curang ditolak, pergantian pembuat ruang |
| Masukan asli | `node tests/input.cjs desk` dan `touch` | Lulus: mouse, keyboard, sentuhan, jeda. Puncak suara 0,93 sampai 0,95 dari batas 1,0 |
| Bingkai sandbox, aturan keamanan ketat, `room` tiruan | `node tests/sandbox.cjs` | Lulus, dua pemain masuk dari menu |
| Geometri setelah diubah ke JSON | sekali jalan | 8 dari 8 berkas identik |
| Layar sempit 360 px, bahasa Inggris | sekali jalan | Tidak ada teks yang keluar layar |

Tes browser butuh server statis: `npx http-server web -p 8123`.

## Beban gambar (kualitas Rendah, kode 77)
Rata-rata 141 panggilan gambar dan 309 ribu segitiga per frame; puncak 398 dan 1,04 juta. Ukuran unduhan sekitar 50 MB.

## Bug yang ditemukan oleh uji dan sudah diperbaiki
- Tombol "Siap" di ruang tunggu tidak berfungsi, sehingga main bersama tidak bisa dimulai.
- Sekering bisa muncul di celah arsip yang tidak terjangkau.
- Pemain lain bisa salah mengira pembuat ruang sudah pergi saat perangkatnya lambat memuat.
- Geometri tidak akan terkirim ke pengunjung tautan publik.

## Belum diuji
- **FPS pada GPU atau ponsel sungguhan.** Target 4K 60 FPS tidak diklaim tercapai.
- Main bersama dengan dua akun claude.ai yang berbeda.
- Safari dan Firefox.
- Suara dengan telinga manusia: hanya tingkat keluarannya yang diukur.
- Keseimbangan kesulitan untuk pemain manusia.
