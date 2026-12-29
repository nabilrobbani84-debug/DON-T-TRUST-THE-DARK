# Environment Final Report

Branch `environment-upgrade`. `main` tidak disentuh.

## 1. Hasil per lokasi

"Terlihat" berarti hanya hiasan dan tidak bisa dinaiki atau dipakai.

| Lokasi | Status | Yang dibangun | Yang belum atau dibatasi |
|---|---|---|---|
| Facility Entrance | baru | jalan aspal retak dan basah, palang dan gerbang geser, pos jaga berlampu yang bisa dimasuki, menara, pagar kawat, mobil, CCTV rusak, rambu, gulma, pinus, bulan | menara hanya terlihat |
| Research Facility Exterior | baru | gedung brutalis bertingkat dengan menara, parabola 11,6 m, tiang antena, 16 modul jendela (sebagian menyala atau retak), dok muat, truk, trafo, genset, dua mobil, papan nama beton | lantai atas gedung hanya terlihat |
| Industrial Zone | baru | tangki kubah, tiga silo, cerobong 24 m, rak pipa, tiga pompa, lemari panel, kontainer, tangga dan jembatan, uap, genangan | jembatan dan tangga hanya terlihat |
| Helipad | baru | pad beton bertanda, lampu merah keliling, helikopter gelap, jaring pengaman, gudang, lampu sorot, kantong angin, tangki bahan bakar, peti evakuasi | kantong angin diam; helikopter tidak bisa dipakai kabur |
| Cave Access | baru | terowongan batu bergelombang sepanjang ±28 m, stalaktit, akar, rangka kayu, lampu kerja, genangan, tetesan | – |
| Main Lobby | baru | kolom dan jendela tinggi, emblem, meja resepsi, kursi tunggu, papan info, tanaman, lampu cincin jatuh, dokumen | – |
| Medical Wing | diperkaya | jendela observasi, lampu operasi, monitor pasien, lemari obat, brankar, tirai isolasi, lampu merah | – |
| Archive | diperkaya | meja baca dengan CRT dan lampu, lemari arsip, tangga, jaring laba-laba | – |
| Power Station | diperkaya | generator menyala, kabel, panel, catwalk dan tangga besi, lampu oranye, uap, kabel yang memercik | catwalk hanya terlihat; percikan berupa kilat cahaya, bukan partikel |
| Flooded Sector | diperkaya | lumut, empat titik bocor, noda karat, lampu sian, tetesan, pintu ke gua | kedalaman air seragam supaya semua pemain tetap bisa melihat dan berjalan |
| Containment | baru | tabung hijau berisi spesimen, enam sel kaca (satu pecah), empat konsol, ruang observasi, lantai cincin | ruang observasi hanya terlihat dari kaca |
| The Core | diperkaya | kolom energi biru-putih setinggi 16 m, mahkota cincin, platform servis, kabel besar, lampu merah dan ungu | platform hanya terlihat |
| Stasiun | tetap | pintu ke lobi | – |

Prop dari sheet yang dipasang: monitor CRT, kotak P3K merah, walkie-talkie, kartu identitas, helm kuning dengan pelindung telinga, masker gas, kotak alat, terminal genggam, tabung gas kuning. Senter memakai model pemain yang sudah ada.

## 2. Perubahan pada permainan

- Alur misi, monster, katup, generator, dan akhir cerita **tidak diganti**.
- Stasiun kini punya pintu timur ke lobi. Tangga buntu di sisi itu dihapus.
- Gua menghubungkan industri dan Flooded Sector, tetapi pintunya terkunci sampai palka terbuka. Jadi teka-teki katup tidak bisa dilewati.
- Area baru berisi persediaan, catatan, dan titik muncul monster. Kadang sekering ketiga ada di sana.
- Di ruang lama, sebagian lantai kini terisi benda (generator, meja baca, monitor). Jalur tetap terbuka dan diuji otomatis.
- Baru: menu **Tur lokasi**, enam suasana cahaya, pilihan resolusi keluaran (1080p, 1440p, 4K), dan skala render internal yang terpisah.

## 3. Resolusi, dengan istilah yang tepat

| Istilah | Nilai |
|---|---|
| Resolusi keluaran | sampai 3840×2160, dipilih di Pengaturan |
| Resolusi render internal | 50–100 % dari keluaran, atau otomatis |
| Upscaling | bilinear + FXAA/MSAA. Bukan TSR, DLSS, atau FSR |
| Resolusi tekstur | 512 sampai 2K |
| Resolusi lightmap | 2048² per area (1024² di preset Performa) |

## 4. Pengujian

Browsernya Chromium dengan render CPU, tanpa GPU.

| Uji | Perintah | Hasil |
|---|---|---|
| Aturan permainan, 400 kode peta, pintu, barang, titik tur | `node --test tests/sim.test.mjs` | 15 dari 15 lulus |
| Permainan otomatis sampai tamat, data akhir | `SEEDS=4 FROM=4000 node tests/play.test.mjs`, `TOUR=3 SEEDS=4 FROM=5000 …` | 8 dari 8 selesai; snapshot terbesar 1.408 dari batas 4.096 byte |
| Permainan otomatis, sebelum bake akhir | seed 1000, 2000, 3000 | 15 dari 15 selesai |
| Tur: 13 tempat dan suasana, resolusi 1080p dan 4K | `node tests/tour.cjs places1`, `places2`, `options` | lulus, tanpa galat halaman |
| Dua pemain | `node tests/coop.cjs` | lulus |
| Mouse, keyboard, sentuhan | `node tests/input.cjs desk`, `touch` | lulus; puncak suara 0,97 dari batas 1,0 |
| Bingkai sandbox tautan | `node tests/sandbox.cjs` | lulus |

Performa: lihat [Performance_Report.md](Performance_Report.md).

## 5. Belum diuji

- FPS di GPU atau ponsel sungguhan, termasuk 4K. **Tidak ada klaim 60 FPS.**
- Safari dan Firefox.
- Dua akun claude.ai yang berbeda pada tautan co-op.
- Suara dengan telinga manusia, dan tingkat kesulitan dengan pemain manusia.

## 6. Yang tidak bisa dikerjakan

- **Unreal Engine 5, Nanite, Lumen, Fab, Megascans:** tidak tersedia di mesin ini. Game ini Three.js/WebGL2; padanannya ada di rencana produksi, bagian 2.
- **Skill atau MCP Unreal/Blender:** tidak terpasang, jadi tidak dipakai. Geometri dan cahaya dibuat dengan skrip Python dan Cycles (`bpy`).

## 7. Mengembalikan versi lama

`git checkout 14a7837` untuk seluruh game sebelum peningkatan, atau `git checkout 14a7837 -- web tools` untuk isi game saja.

## 8. Gambar

Sebelum: `screens/before/`. Sesudah: `screens/after/`: 13 lokasi (`loc_`), 7 suasana (`mood_`), 6 material (`mat_`), 6 prop (`prop_`), dan dua tangkapan asli 3840×2160 pada skala render 100 % (`4k_`). Gambar 4K dihitung perlahan oleh CPU; itu bukti resolusi, bukan bukti kelancaran.
