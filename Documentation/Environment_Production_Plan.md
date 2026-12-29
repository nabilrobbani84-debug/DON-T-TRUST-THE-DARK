# Environment Production Plan

## 1. Peta dan sambungan

Koordinat meter, x = timur, y = utara. Area lama **tidak dipindahkan**. Area baru disambung ke dinding yang belum terpakai.

```
                         [helipad]
                             |
[station]--d8--[lobby]--d9--[exterior]--[entrance]
   |    |                    |
[medical][pipes]          [industrial]
   |  \   |                  |
   | [archive]            [cave]
   |      |                  |
   |   [flooded]-----d10-----+
   |      |
   +---[core]--d11--[containment]
```

| Area | Batas (x0, y0, x1, y1) | Fungsi dalam permainan |
|---|---|---|
| lobby | 13, 0 … 37, 19 | penghubung stasiun dan dunia luar, landmark |
| exterior | 37, −14 … 77, 34 | halaman depan gedung |
| entrance | 77, −8 … 112, 28 | gerbang, pos jaga, jalan buntu |
| industrial | 42, −46 … 77, −14 | persediaan, jalur ke gua |
| helipad | 46, 34 … 76, 62 | persediaan, titik pandang |
| cave | 18, −34 … 42, −19 | jalan alternatif ke flooded (terkunci sampai palka terbuka) |
| containment | 14, −50 … 32, −34 | wilayah paling berbahaya, sesudah The Core dapat dicapai |

Alur misi (sekering, katup, generator, kereta) tetap. Area baru berisi persediaan, catatan, titik muncul monster, dan kadang sekering ketiga.

## 2. Padanan teknologi

| Diminta (UE5) | Dipakai di sini |
|---|---|
| Lumen GI | Global illumination Cycles yang dibake dalam 4 kelompok cahaya, dinyalakan/dipadamkan saat berjalan |
| Nanite/LOD | Mesh hemat; vegetasi 2 tingkat LOD instanced |
| Virtual Shadow Maps | Bayangan bake + shadow map untuk senter pemain |
| Lumen/SSR reflection | Refleksi planar pada lantai basah |
| Volumetric Fog | Kabut analitik + ray-march berkas senter + kabut jarak berwarna |
| Niagara | Hujan, debu, uap, percikan sebagai partikel shader |
| World Partition | Streaming per area, frustum dan portal culling |
| TSR | Skala render internal + FXAA/MSAA. **Bukan** upscaler temporal. |

## 3. Material baru

| Nama | Ulangan | Resolusi | Sumber |
|---|---|---|---|
| asphalt | 4 m | 1K | sintesis: agregat, tambalan, retak |
| brut | 4 m | 1K | pindaian beton + cetakan papan bekisting, alur air |
| forest | 3 m | 1K | Poly Haven `forrest_ground_03` |
| moss | 2,5 m | 1K | Poly Haven `mossy_rock` |
| bark | 1 m | 512 | Poly Haven `bark_brown_02` |
| terrazzo | 2,4 m | 1K | pindaian terazo + nat, aus |
| container | 2,4 m | 1K | sintesis baja bergelombang |
| needles, grass | sprite | 512 | sintesis |
| fence | 0,6 m | 256 | sintesis kawat jalin |
| decals2 | atlas 4×4 | 1,5K | sintesis: emblem, rambu, noda |

4K tidak dipakai untuk tekstur karena jarak pandang terdekat (sekitar 0,5 m) sudah terpenuhi oleh 250–850 texel/m; 4K hanya akan menambah unduhan.

## 4. Pencahayaan

Kelompok 0 lampu, 1 lampu rusak, 2 merah, 3 listrik utama (dalam ruang) **atau** bulan + langit (area terbuka dan lobi).

| Suasana | Pemicu dalam game | Rupa |
|---|---|---|
| Normal | awal | lampu + bulan |
| Emergency | setelah listrik pulih (lockdown) | merah berdenyut, lampu utama turun |
| Power Failure | pemadaman | biru gelap, hanya bulan/sisa cahaya |
| Danger | diburu | merah, kontras naik |
| Psychological | kewarasan rendah | abu-abu, saturasi turun, distorsi |
| Final Battle | kereta akan berangkat / penghapusan | merah-oranye kuat |

## 5. Prop kunci per area

- **Entrance:** jalan aspal retak, palang + gerbang geser, pos jaga berlampu, menara, pagar kawat berkarat, mobil terbengkalai, CCTV rusak, rambu, kabel, gulma, pinus.
- **Exterior:** gedung brutalis bertingkat, piringan antena, menara antena, lampu merah, generator, area muat, jendela redup/pecah.
- **Industrial:** tangki kubah, silo, cerobong, jembatan baja, pipa, katup, kontainer, panel, uap.
- **Helipad:** pad beton + tanda H, lampu keliling, helikopter gelap, pagar, kotak evakuasi.
- **Cave:** terowongan batu tak beraturan, genangan, akar, tetesan, lampu kerja oranye.
- **Lobby:** kolom tinggi, jendela tinggi, emblem, dua meja resepsi, kursi tunggu, papan info, tanaman, pintu keamanan, dokumen.
- **Containment:** tabung hijau berisi spesimen, lantai cincin, sel kaca, konsol, rambu, kaca pecah.
- **Core:** tabung vertikal biru-putih, rangka baja, kabel besar, platform bertingkat, lampu merah.
- **Power:** generator besar, trafo, panel, kabel tegangan tinggi, catwalk, uap, lampu oranye.

Skala: pintu 2,3 m, meja 0,75 m, pagar 2,6 m, railing 1,05 m, anak tangga 0,18 m, karakter 1,75–1,85 m.

## 6. Streaming

1. Awal: `station`, karakter, barang, material inti.
2. Tetangga dari area pemain dimuat di latar belakang; berikutnya tetangga dari tetangga.
3. Data tabrakan dan navigasi semua area (kecil) dimuat di awal, jadi aturan permainan tidak bergantung pada streaming.
4. Area yang jauh dilepas dari memori GPU, dan dikirim ulang saat didekati.

## 7. Anggaran

| | Performance | Balanced | High | Cinematic |
|---|---|---|---|---|
| Draw call (target) | ≤ 350 | ≤ 450 | ≤ 550 | ≤ 650 |
| Triangles (target) | ≤ 1,0 jt | ≤ 1,4 jt | ≤ 2,0 jt | ≤ 2,5 jt |
| Vegetasi | 35 % | 60 % | 85 % | 100 % |
| Lightmap | 1K | 2K | 2K | 2K |

Ini target, bukan hasil. Hasil terukur ditulis di `Performance_Report.md`.

## 8. Tahap dan checkpoint

Satu commit per tahap di branch `environment-upgrade`; `main` tidak disentuh.
