# Material Upgrade Report

Laporan ini hanya memuat material yang benar-benar terpasang di game. Ukuran dibaca langsung dari berkas di `web/assets/tex/`.

## 1. Ringkasan

- Tekstur lama **tidak diganti dan tidak ditimpa**. Material baru ditambahkan sebagai berkas baru.
- Setiap material memakai tiga peta: warna (`_a`), normal (`_n`), dan roughness + metalness + AO (`_r`).
- Resolusi: sebagian besar 1K, material kecil 512, dinding rumah sakit 2K, atlas noda dan rambu 1,5K. **Tidak ada tekstur 4K.** Alasannya ada di bagian 5.

## 2. Material baru

| Material | Ulangan | Warna/normal | Kepadatan | Dibuat dari | Dipakai di |
|---|---|---|---|---|---|
| `asphalt` | 4 m | 1K | 256 texel/m | sintesis: agregat, tambalan galian, retak yang ditutup aspal, lumpur | jalan gerbang, halaman, industri |
| `brut` | 4 m | 1K | 256 texel/m | pindaian beton + cetakan papan bekisting, lubang pengikat, alur air | gedung, dinding, pilar, pembatas jalan |
| `forest` | 3 m | 1K | 341 texel/m | pindaian Poly Haven `forrest_ground_03` | tanah hutan, taman |
| `growth` | sprite | 1K | – | warna dari pindaian Poly Haven `mossy_rock`, tepi sintesis | lumut di dinding Flooded Sector |
| `bark` | 1 m | 512 | 512 texel/m | pindaian Poly Haven `bark_brown_02` | batang pinus, akar gua, tiang kayu |
| `terrazzo` | 2,4 m | 1K | 427 texel/m | pindaian terazo + nat dan keausan | lantai lobi |
| `container` | 2,4 m | 1K | 427 texel/m | sintesis baja bergelombang, karat | kontainer, genset, gudang |
| `hazard` | 0,8 m | 256 | 320 texel/m | sintesis garis bahaya | dok muat, sel kurungan, kotak alat |
| `needles`, `grass` | sprite | 512 | – | sintesis | pinus, gulma |
| `fence` | 0,6 m | 512 | 853 texel/m | sintesis kawat jalin | pagar, jaring helipad |
| `decals2` | atlas 4×4 | 1,5K | – | sintesis | emblem, "B2", cap tangan, kaca retak, rambu, jaring laba-laba, noda air |

Turunan tanpa berkas baru (tekstur yang ada, warna dan ulangan berbeda): `cavewall`, `cavefloor` (batu), `pad` (beton helipad), `carpaint` (cat mobil).

Bahan bercahaya baru: jendela hangat dan dingin, `blue`, `plasma`, `toxic`, `violet`, `sodium`. Cairan tabung: `greentank`, `bluetank`.

## 3. Variasi permukaan

| Diminta | Cara di game |
|---|---|
| Basah dan genangan | Peta genangan per area mengubah roughness, warna, dan normal; lantai memantulkan area sekitar lewat refleksi planar. Riak hujan hanya di area terbuka. |
| Karat, kotor, aus | Sudah ada di peta warna/roughness, ditambah noda dan lelehan karat dari atlas. |
| Pengulangan tekstur | Aspal, tanah hutan, lantai dan dinding gua, serta pad memakai pencampuran dua skala dan arah supaya pola tidak terlihat berulang. |
| Tepi tidak setajam silet | Balok, kusen, dan mesin memakai bevel 5–50 mm. |
| Kedalaman kaca | Kaca kotor dan retak memakai lapisan terpisah; kaca bersih memantulkan cahaya. |

## 4. Koreksi yang ditemukan saat pemeriksaan

Semua permukaan lengkung diperiksa arahnya secara numerik. Yang terbalik dan sudah diperbaiki: badan dan kaca helikopter, atap dan kaca mobil, kaca truk, dinding gua, ujung kontainer, tirai isolasi. Sebelum diperbaiki, bagian ini tembus pandang atau hitam.

## 5. Kenapa bukan 4K

- Permintaan dokumen adalah kepadatan texel yang wajar, "tidak semua 4K".
- Pada jarak 1,5 m, layar 3840×2160 dengan sudut pandang bawaan (74° vertikal) menampilkan sekitar 950 piksel per meter. Jadi pada 4K asli, tekstur 256–850 texel/m **akan terlihat sedikit lunak dari dekat**. Ini kompromi yang disengaja.
- Naik ke 4K untuk semua material akan memperbesar unduhan tekstur sekitar 16 kali dari 1K dan memberatkan memori ponsel.
- Bila nanti diperlukan, `asphalt`, `brut`, dan `terrazzo` adalah kandidat pertama untuk 2K. Generatornya (`tools/textures_env.py`) tinggal diubah ukurannya.

## 6. Yang tidak ada

- Tidak ada Megascans atau aset Fab; akses ke sana tidak tersedia di mesin ini.
- Tidak ada displacement atau parallax. Relief dinding gua adalah geometri asli, relief lain memakai normal map.
- Tidak ada material kain, rambut, atau kulit baru untuk karakter; itu di luar permintaan ini.
