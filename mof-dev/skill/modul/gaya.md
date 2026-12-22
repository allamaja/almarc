# Modul · gaya visual (inspirasi)

Muat saat pengguna ingin memilih atau menjelajah gaya. Ini inspirasi, bukan template. Referensi atau permintaan gaya dari pengguna didahulukan. Bila arahan diserahkan padamu, pilih satu gaya yang cocok dengan tujuan dan alat, sebut alasannya, lalu buat preview. Metode produksi dipilih dari alat yang terdeteksi (`docs/production-capabilities.md`).

1. **Editorial motion graphics.** Penjelasan isu, kampanye informatif. Bentuk datar, grid jelas, satu elemen bergerak per saat; 2–3 warna brand, huruf tebal; musik ritmis ringan selaras pergantian layar. Hindari banyak elemen bergerak bersamaan. Metode: HTML/CSS/SVG + Chromium, Remotion, atau Python/Pillow.
2. **Infografis dan data.** Angka, perbandingan, proses. Satu angka atau perbandingan per layar, label langsung pada grafik, satu warna sorot untuk temuan utama; VO jelas, musik minimal. Hindari grafik padat dan angka tanpa sumber. Metode: Python/Pillow atau SVG; verifikasi angka sebelum render.
3. **Ilustrasi 2D atau kolase.** Cerita ringan, komunitas. Lapisan potongan dengan geser dan skala halus, palet hangat terbatas, tekstur kertas boleh; efek suara lembut. Hindari gaya tokoh khas karya lain dan aset tanpa izin. Metode: Remotion atau FFmpeg.
4. **Dokumenter foto dan footage.** Laporan kegiatan, kisah lapangan. Variasi jauh, sedang, dekat; gerak pelan pada foto; warna natural dan konsisten; suara asli, VO, musik tipis. Hindari foto orang atau anak tanpa izin tertulis. Metode: FFmpeg, Remotion untuk gerak foto.
5. **Kinetic typography.** Kutipan, pesan pendek, ajakan. Kata kunci besar, satu gagasan per layar, gerak mengikuti irama ucapan, kontras tinggi. Hindari teks panjang dan animasi lebih cepat dari waktu baca. Metode: HTML/CSS + Chromium atau Remotion.
6. **Brand storytelling.** Profil lembaga, cerita dampak. Satu tokoh atau benda yang berubah dari awal ke akhir; ikuti profil brand aktif, tanpa membawa brand lain. Hindari logo panjang di awal dan klaim tanpa verifikasi. Catat hak aset di `rights.json`.

Sumber: disusun dengan kata sendiri; tidak menyalin demo, aset, atau teks Lemo-Opuscar (panduannya berlisensi CC BY-NC 4.0). Lihat `BASELINE.md`.
