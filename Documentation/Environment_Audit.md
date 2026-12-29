# Environment Audit

Kondisi proyek **sebelum** pekerjaan upgrade (commit `14a7837`). Semua angka di sini diukur dari berkas dan dari renderer, bukan perkiraan.

## 1. Engine dan alat

| Hal | Temuan |
|---|---|
| Engine | Three.js 0.182, WebGL2, modul ES tanpa bundler. **Bukan Unreal Engine.** Tidak ada `.uproject`, Blueprint, atau C++ di repo maupun di mesin ini. |
| Pembuatan aset | Python: `bpy` 5.3.1 (Blender tanpa jendela) untuk membake cahaya global dengan Cycles, NumPy untuk tekstur, Intel OIDN 1.4.3 untuk denoise. |
| Hardware mesin kerja | 4 core CPU, 15 GB RAM, **tanpa GPU**. Rendering di sini memakai SwiftShader (CPU). |
| Skill/MCP yang disebut di prompt | Skill Unreal Engine, Blender MCP, dan Superpowers **tidak terpasang** di sesi ini, jadi tidak dipakai. Alternatifnya: skrip `tools/*.py` di repo. |
| Komputer pengguna | Tidak ada yang tersambung. |

Akibatnya, fitur khusus Unreal (Nanite, Lumen, Virtual Shadow Maps, TSR, Niagara, World Partition) tidak bisa "diaktifkan". Padanannya di proyek ini ada di Production Plan bagian 2.

## 2. Lokasi: sheet dibanding game

| Lokasi di sheet | Ada di game? | Kondisi |
|---|---|---|
| Facility Entrance | **Tidak ada** | harus dibuat |
| Research Facility Exterior | **Tidak ada** | harus dibuat |
| Industrial Zone | **Tidak ada** | harus dibuat |
| Helipad | **Tidak ada** | harus dibuat |
| Cave Access | **Tidak ada** | harus dibuat |
| Main Lobby | **Tidak ada** | harus dibuat |
| Medical Wing | `medical` | bagus; aksen merah kurang, tidak ada jendela observasi, lampu operasi, monitor |
| Archive | `archive` | cukup; tidak ada meja pusat/CRT sebagai pusat ruang, rak seragam |
| Power Station | `pipes` | ruang pipa; **tidak ada generator, trafo, panel, catwalk, cahaya oranye** |
| Flooded Sector | `flooded` | paling dekat dengan sheet; kurang lumut, tetesan, pipa bocor |
| Containment | **Tidak ada** | harus dibuat |
| The Core | `core` | besar, tetapi **tidak ada tabung vertikal biru**, platform bertingkat, kabel besar |
| (stasiun + kereta) | `station` | tidak ada di sheet; tetap dipertahankan karena menjadi awal dan akhir misi |

## 3. Pengukuran awal

Triangles dan ukuran dari berkas aset. Draw call dari `renderer.info` pada 1600×900, satu area terlihat, termasuk pass refleksi dan bayangan senter.

| Area | Triangles props | Geometri (base64) | Lightmap | Texel/m | Draw call Performance / High | Triangles Performance / High |
|---|---|---|---|---|---|---|
| station (+ 3 rekan) | 60 k | 3,4 MB | 0,1 MB | 53,5 | 117 / 185 | 345 k / 515 k |
| medical | 39 k | 2,2 MB | 0,1 MB | 62,2 | 91 / 106 | 102 k / 140 k |
| archive | 70 k | 5,2 MB | 0,1 MB | 60,8 | 36 / 48 | 144 k / 212 k |
| pipes | 44 k | 2,5 MB | 0,1 MB | 86,7 | 52 / 65 | 101 k / 145 k |
| flooded | 25 k | 1,4 MB | 0,1 MB | 89,5 | 58 / 72 | 59 k / 84 k |
| core | 85 k | 5,2 MB | 0,1 MB | 38,8 | 71 / 87 | 179 k / 255 k |

Seluruh `web/assets`: 51 MB (geometri 28 MB, tekstur 14 MB, suara 5,5 MB, karakter 2,7 MB, lightmap 0,8 MB).
FPS di GPU sungguhan **belum pernah diukur** karena mesin ini tidak punya GPU.

## 4. Aset

- **Layak dipakai lagi:** 22 material PBR 1K–2K, kit modeling (`tools/kit.py`), pintu dan barang (`movable`), karakter, monster, suara.
- **Perlu diperbaiki:** `pipes`, `core`, `archive`, `medical`, `flooded` (lihat bagian 2).
- **Perlu dibuat:** aspal, beton bekisting (brutalis), tanah hutan, batu berlumut, kulit pohon, daun pinus, rumput, pagar kawat, terazo lobi, lembar decal kedua (emblem, rambu, "B2", telapak tangan, retakan kaca).
- **Sumber:** pindaian CC0 Poly Haven/ambientCG yang sudah ada di mesin kerja (`forrest_ground_03`, `mossy_rock`, `bark_brown_02`, `rock_05`, beton, terazo), sisanya sintesis prosedural sendiri.

## 5. Masalah rendering

1. Tidak ada langit, bulan, atau cahaya langit; dunia di luar ruangan hitam total.
2. Kabut meredup ke hitam, sehingga siluet jauh tidak mungkin terlihat.
3. Tidak ada hujan, angin, atau vegetasi.
4. Hanya tiga keadaan cahaya (normal, padam, lockdown); sheet meminta enam.
5. Lantai luas akan memperlihatkan pengulangan tekstur (tidak ada pemecah pola).
6. Preset kualitas tidak membedakan resolusi output dan resolusi render internal secara terbuka.

## 6. Masalah performa

1. Semua area dimuat sekaligus saat awal. Dengan 7 area baru, waktu muat dan memori akan membengkak.
2. Area terbuka saling terlihat; draw call bisa berlipat bila semua digambar.
3. Pass refleksi menggambar ulang adegan; di luar ruangan ini mahal.
4. Peta navigasi dibatasi 37,8 × 66 m.

## 7. Risiko perubahan

| Risiko | Pencegahan |
|---|---|
| Merusak misi, monster, co-op | Aturan inti tidak diganti. Seluruh tes aturan dan tes tamat otomatis dijalankan ulang. |
| Jalan pintas baru melewati teka-teki katup | Pintu gua–flooded terkunci sampai palka terbuka. |
| Pesan jaringan melewati 4.096 byte | Ukuran snapshot terbesar diukur ulang. |
| Dekorasi memblokir jalur | Tes mencari jalur dari stasiun ke setiap titik penting di semua area. |
| Ukuran unduhan | Pemuatan per area saat didekati (streaming), bukan sekaligus. |
| Stasiun, pipes, core, flooded dibake ulang | Sumber lama ada di Git; `git checkout 14a7837 -- web/assets` mengembalikannya. |

## 8. Prioritas

1. Mesin: langit, kabut berwarna, bulan pada bake, vegetasi instanced, hujan, streaming, enam suasana.
2. Vertical slice: Facility Entrance dan Main Lobby.
3. Exterior, Industrial, Helipad, Cave.
4. Containment, lalu The Core dan Power Station (jarak terbesar dari sheet), Archive, Medical, Flooded.
5. Uji ulang, pengukuran, laporan.
