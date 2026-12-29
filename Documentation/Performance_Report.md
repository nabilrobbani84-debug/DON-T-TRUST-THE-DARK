# Performance Report

**Belum ada angka FPS untuk GPU sungguhan.** Mesin uji tidak punya GPU, jadi target 60 FPS, termasuk pada 4K, belum terbukti dan tidak diklaim.

## 1. Cara mengukur

- Mesin: 4 inti CPU, RAM 15 GB, tanpa GPU. Chromium headless dengan SwiftShader (WebGL2 dihitung oleh CPU).
- 1600×900, skala render 100 % kecuali preset Performa (75 %), senter menyala, titik pandang yang sama dengan menu Tur lokasi, semua area sudah dimuat.
- *Draw call* dan segitiga mencakup pass refleksi dan bayangan. Angka ini sama di mesin mana pun.
- Milidetik adalah rata-rata 1 sampai 4 frame di CPU. Gunakan hanya untuk membandingkan area dan preset, **bukan** untuk menebak FPS di GPU.

## 2. Hasil per area dan preset

Format: draw call / segitiga / ms di CPU.

| Area | Performa | Seimbang | Tinggi | Sinematik |
|---|---|---|---|---|
| Facility Entrance | 230 / 179k / 665 | 275 / 275k / 1219 | 280 / 315k / 1416 | 283 / 346k / 1570 |
| Facility Exterior | 230 / 237k / 502 | 304 / 419k / 896 | 305 / 456k / 1163 | 308 / 471k / 1244 |
| Industrial Zone | 209 / 244k / 539 | 254 / 419k / 1454 | 257 / 437k / 1568 | 256 / 473k / 1329 |
| Helipad | 110 / 86k / 430 | 125 / 118k / 804 | 125 / 146k / 1035 | 124 / 178k / 1161 |
| Cave Access | 132 / 187k / 518 | 158 / 307k / 962 | 158 / 316k / 1013 | 157 / 320k / 1129 |
| Main Lobby | 182 / 178k / 488 | 216 / 271k / 871 | 217 / 277k / 983 | 216 / 281k / 1105 |
| Medical Wing | 138 / 156k / 395 | 155 / 209k / 761 | 155 / 209k / 763 | 154 / 209k / 859 |
| Archive | 64 / 168k / 539 | 77 / 242k / 943 | 77 / 242k / 1379 | 76 / 242k / 1222 |
| Power Station | 86 / 134k / 469 | 105 / 187k / 809 | 106 / 187k / 992 | 105 / 187k / 1004 |
| Flooded Sector | 98 / 84k / 491 | 113 / 110k / 818 | 115 / 110k / 999 | 114 / 110k / 990 |
| Containment | 80 / 111k / 566 | 96 / 154k / 903 | 97 / 154k / 1043 | 98 / 154k / 1140 |
| The Core | 95 / 225k / 513 | 111 / 315k / 897 | 112 / 315k / 1017 | 114 / 315k / 1169 |
| Stasiun | 76 / 131k / 477 | 91 / 189k / 799 | 92 / 190k / 931 | 93 / 190k / 1045 |

Terberat: Facility Exterior dan Industrial Zone, karena keduanya terbuka dan melihat area tetangga.

## 3. Dibandingkan dengan sebelum peningkatan

| Area | Draw call, Performa | Segitiga, Performa | Draw call, Tinggi | Segitiga, Tinggi |
|---|---|---|---|---|
| Stasiun | 117 → 76 | 345k → 131k | 185 → 92 | 515k → 190k |
| Medical Wing | 91 → 138 | 102k → 156k | 106 → 155 | 140k → 209k |
| Archive | 36 → 64 | 144k → 168k | 48 → 77 | 212k → 242k |
| Power Station | 52 → 86 | 101k → 134k | 65 → 106 | 145k → 187k |
| Flooded Sector | 58 → 98 | 59k → 84k | 72 → 115 | 84k → 110k |
| The Core | 71 → 95 | 179k → 225k | 87 → 112 | 255k → 315k |

Ruang lama yang diperkaya kini lebih berat: draw call naik sekitar 1,3 sampai 1,8 kali. Stasiun turun karena titik ukurnya berbeda (dulu tiga rekan ikut terlihat), jadi baris itu bukan penghematan.

## 4. Ukuran data

| Area | Geometri | Lightmap |
|---|---|---|
| Facility Entrance | 1.9 MB | 0.13 MB |
| Facility Exterior | 3.2 MB | 0.14 MB |
| Industrial Zone | 5.0 MB | 0.10 MB |
| Helipad | 1.1 MB | 0.11 MB |
| Cave Access | 1.0 MB | 0.04 MB |
| Main Lobby | 2.4 MB | 0.20 MB |
| Medical Wing | 3.1 MB | 0.18 MB |
| Archive | 5.7 MB | 0.11 MB |
| Power Station | 3.1 MB | 0.17 MB |
| Flooded Sector | 1.6 MB | 0.11 MB |
| Containment | 2.5 MB | 0.13 MB |
| The Core | 6.0 MB | 0.15 MB |
| Stasiun | 3.3 MB | 0.14 MB |

Seluruh `web/assets`: 78 MB (geometri 49, tekstur 19, suara 5.7, karakter 2.7, lightmap 1.7). Sebelumnya 51 MB.

**Unduhan sampai menu tampil: 25,5 MB** tanpa kompresi server, diukur lewat protokol jaringan browser. Area lain diunduh saat pemain mendekat. Dalam tur, setelah 7 tempat dikunjungi totalnya 47,0 MB; pada sesi terpisah, setelah 6 tempat lainnya 31,5 MB.

## 5. Yang dipakai untuk menjaga beban

| Diminta | Di game |
|---|---|
| Culling | Per area lewat bukaan pintu yang terlihat di layar; area dua pintu jauhnya hanya digambar jika bukaannya tampak dan berjarak di bawah 48 m (luar) atau 26 m (dalam) |
| Streaming | Hanya stasiun dan tokoh sebelum menu; area lain menyusul. Jumlah area yang disimpan di memori: 4 / 6 / 9 / 13 menurut preset |
| Instancing | Pinus, pohon mati, dan rumput |
| LOD | Pinus punya versi dekat dan jauh; rumput punya jarak gambar. Prop lain tidak punya LOD |
| Cahaya | Statis, di-bake ke lightmap dan vertex. Senter adalah satu-satunya lampu dengan bayangan dinamis |

## 6. Isi preset

| | Performa | Seimbang | Tinggi | Sinematik |
|---|---|---|---|---|
| Skala render | 75 % | 100 % | 100 % | 100 % |
| Antialias | FXAA | FXAA | MSAA 4× | MSAA 4× |
| Resolusi refleksi | 30 % | 40 % | 50 % | 75 % |
| Langkah kabut volumetrik | 6 | 10 | 14 | 24 |
| Bayangan senter | 512 | 1024 | 1024 | 2048 |
| Lightmap | 1024 | 2048 | 2048 | 2048 |
| Kepadatan vegetasi | 35 % | 60 % | 85 % | 100 % |
| Jarak pandang luar | 55 m | 75 m | 95 m | 120 m |

Denah, tabrakan, barang, dan monster sama di semua preset.

## 7. Langkah berikutnya

1. Ukur di perangkat Anda: Pengaturan → **Tampilkan FPS**. Baris itu menampilkan FPS, draw call, segitiga, dan resolusi render. Pilih **Skala render 100%** agar skala otomatis tidak mengubah hasil, buka Tur lokasi, lalu catat perangkat, preset, dan resolusi keluaran.
2. Jika Exterior atau Industrial tersendat, mulai dari preset Performa, lalu turunkan skala render.
3. Optimasi yang paling berguna jika diperlukan: menggabungkan material di Entrance dan Exterior, serta LOD untuk prop besar.
