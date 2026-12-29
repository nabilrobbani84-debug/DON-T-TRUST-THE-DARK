# Don't trust the dark

Horor psikologis orang pertama untuk 1 sampai 4 pemain, langsung di browser.

Jalankan: `npx http-server web -p 8123`, lalu buka `http://localhost:8123`.

Peta terdiri dari 13 area: lima di luar ruang dan delapan di dalam. **Tur lokasi** di menu utama membuka semuanya tanpa monster, lengkap dengan enam suasana cahaya.

Membangun ulang area: `cd tools`, lalu `python3 bake.py <area> ../build --size 2048 --spp 16`, `python3 movable.py ../build`, `python3 flora.py ../build`, `python3 pack.py`. Butuh paket Python `bpy`.

Dokumen: [rancangan game](docs/GDD.md), [rancangan teknis](docs/TDD.md), [status](docs/ROADMAP.md), [laporan uji](docs/TESTS.md), [sumber aset](docs/CREDITS.md).

Peningkatan lingkungan: [audit](Documentation/Environment_Audit.md), [rencana](Documentation/Environment_Production_Plan.md), [material](Documentation/Material_Upgrade_Report.md), [performa](Documentation/Performance_Report.md), [laporan akhir](Documentation/Environment_Final_Report.md).
