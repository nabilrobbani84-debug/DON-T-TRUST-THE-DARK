# Rancangan teknis

## Mengapa WebGL, bukan Unreal Engine 5
Lingkungan kerja ini tidak punya Unreal Engine, GPU, maupun komputer yang tersambung. Prompt meminta pengganti yang bekerja jika kemampuan inti tidak tersedia, jadi game dibuat dengan Three.js 0.182 dan bisa dimainkan langsung di browser.

## Susunan kode (`web/js`)
| Berkas | Tugas |
|---|---|
| `world.js` | Peta, pintu, tabrakan, pencarian jalur. Murni, tanpa browser |
| `sim.js` | Aturan, musuh, pengarah, rekan AI, akhir cerita, snapshot. Murni, bisa diuji di Node |
| `gfx.js`, `shaders.js` | Renderer: lightmap, pantulan lantai, kabut, bayangan senter, bloom |
| `chars.js`, `view.js` | Tokoh beranimasi, benda dunia, tangan orang pertama, halusinasi |
| `audio.js` | Suara 3D, gema tiap sektor, enam tahap musik |
| `net.js` | Main bersama |
| `ui.js`, `i18n.js`, `main.js` | Layar, bahasa, masukan, putaran utama |

## Jalur aset
`tools/sectors.py` dan `kit.py` membangun ruangan di Blender. `bake.py` menghitung cahaya dengan Cycles (2048 px, 40 sampel) dalam empat kelompok lampu: normal, rusak, penguncian, dan listrik utama. `denoise.py` membersihkannya. `characters.py` membuat tokoh dan musuh, `voice.py` suara, `sound.py` musik dan efek. `pack.py` mengubah geometri di `build/geo` menjadi JSON, karena berkas biner tidak terkirim ke pengunjung tautan publik.

## Main bersama
- Pembuat ruang menjalankan dunia. Ia mengirim snapshot (terbesar yang teramati 1.439 byte, batas 4.096).
- Pemain lain mengirim posisi dan antrean permintaan bernomor. Pembuat ruang memeriksa jarak, isi tas, dan kecepatan sebelum menerima.
- Jika pembuat ruang pergi, pemain lain mengambil alih dari snapshot terakhir.
- Semua data dari pemain lain dianggap tidak tepercaya dan disaring sebelum ditampilkan.
- Batas: pemain dalam ruang yang sama dianggap teman. Ini bukan server anti-curang.

## Privasi
Tidak ada mikrofon, rekaman, akun, atau pengiriman data ke pihak lain. Font dimuat dari Google Fonts. Pengaturan dan arsip disimpan di browser pemain saja.
