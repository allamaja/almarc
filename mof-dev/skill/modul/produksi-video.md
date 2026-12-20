# Modul · produksi video

Urutan kerja dari permintaan sampai paket serah terima. Semua perintah dijalankan dari folder `mof-dev`. Pakai folder kerja di luar `mof-dev`, dengan path pendek bila di Windows.

1. **Lingkungan.** `python -B -m mof lingkungan`. `bisa` menyebut backend yang siap. Bila ffmpeg tidak ada, berhenti dan muat `modul/pasang-alat.md`. Jangan memasang sendiri.
2. **Kebutuhan.** Pastikan tujuan, kanal, dan durasi. Bila pengguna tidak punya bahan, jelaskan bahwa proyek awal memakai gambar polos dan nada pengganti (placeholder), bukan hasil akhir.
3. **Proyek.** Tanpa bahan: `python -B -m mof baru FOLDER --intake intake.json --shot "Teks 1" --shot "Teks 2" --detik 5 --fps 30 --tekstur`. Dengan `--intake`, profil render dibuat dari profil intake merek (tanpa itu, profil contoh bernama "Contoh sintetis"). `--detik` harus bilangan bulat. `baru` membuat `project.json`, `profil/profile.json`, `arah/dasar.json`, `rights.json`, `vo.wav` (nada pengganti). Bentuk `intake.json`: salin `examples/brand-kebun.json` dan isi ulang (bidang `nama`, `warna`, `tujuan`, `audiens`, `kanal`, `tone`, `klaim`, `approval`, `audio`). Bidang `audio` dikenali bila memuat "senyap" (tanpa suara), "musik", atau "vo"/"suara"/"narasi"; kata lain jatuh ke senyap dan muncul di `perlu_keputusan`. Mode senyap berarti QC memakai `--profile senyap`; `bersuara` hanya untuk master yang memang berisi audio. `baru` membuat shot berurutan; `--detik 5` berarti tiap shot 5 detik. Dengan bahan: ikuti `modul/bahan-dan-vo.md`.
4. **Brand.** Baca `perlu_keputusan` dari `baru --intake` dan tanyakan yang penting (warna merek, font, logo). Jangan mengarang logo. Tanpa `baru` (bahan sendiri): `python -B -m mof profil dari-intake intake.json FOLDER-BARU`, yang juga membuat `rights.json` kosong untuk merek itu.
5. **Arah visual.** `python -B -m mof arah pilih intake.json --simpan FOLDER/arah/pilihan.json`. Sampaikan rekomendasi dan alasannya dalam satu kalimat, dan bahwa itu aturan sederhana, bukan penilaian artistik. Bila hasilnya memuat `peringatan_lingkungan` (preset bergerak tetapi Remotion belum siap), katakan **sebelum render** bahwa gerak tidak akan tampil, dan tawarkan lanjut tanpa gerak atau pemasangan dengan persetujuan. Untuk tingkat terpandu, ajukan `pertanyaan_terpandu`.
6. **Hak aset.** Isi `rights.json` untuk setiap aset (lihat `modul/hak-dan-etika.md`). Peringatan tidak menghentikan render, tetapi sampaikan ke pengguna.
7. **Validasi.** `python -B -m mof validate project.json --profile master`. Perbaiki galat sebelum render.
8. **Preview.** `python -B -m mof compose project.json preview-1.mp4 --format portrait --brand profil/profile.json --direction arah/pilihan.json --backend auto --preview 0 90`. `--backend auto` memilih Remotion bila gerak diminta dan siap, selain itu ffmpeg, dan melaporkan `alasan_backend`. Sampaikan alasannya bila gerak tidak tampil. `--preview AWAL AKHIR` dihitung dalam frame: shot ke-n baru mulai pada detik awalnya dikali fps (dua shot 5 detik pada 30 fps: shot 2 mulai di frame 150). Bila laporan memuat peringatan `caption-diperkecil`, sampaikan bahwa huruf diperkecil agar caption terpanjang muat, dan tawarkan memperpendek caption.
9. **Master.** Perintah sama tanpa `--preview`, dengan nama keluaran baru.
10. **QC.** `python -B -m mof qc-master master-1.mp4 project.json --profile bersuara --sheet inspeksi.html` (`senyap` bila tanpa audio). Kode keluar 2 berarti ada peringatan untuk dibaca, bukan kegagalan. Lembar inspeksi memperlihatkan awal, tengah, dan akhir tiap shot. Peringatan freeze pada gambar diam itu wajar. Bila kamu tidak bisa melihat gambar, katakan bahwa tampilan belum diperiksa.
11. **Revisi satu shot.** Ubah satu shot di `project.json`, render ulang dengan nama baru. Preview rentang shot itu bila ingin cepat.
12. **Paket.** `python -B -m mof paket project.json paket-serah --brand profil/profile.json --direction arah/pilihan.json`. Paket berisi sumber (proyek, profil, arah, aset, catatan hak) dan **tidak** memuat master mp4. Serahkan master secara terpisah. Pemulihan: `python -B -m mof pulih paket-serah.zip folder-baru`.

## Yang kamu laporkan di akhir
Apa yang dibuat dan di mana. Hasil otomatis (frame, loudness, QC, peringatan hak) dan apa yang belum ditinjau manusia: putar normal, dengar, keterbacaan di ponsel, izin, kebenaran klaim. Jangan menyebut video "siap tayang".

## Catatan
- **Poster atau gambar diam:** alat hanya menghasilkan video. Katakan itu. Yang bisa disiapkan: profil, arah, catatan hak, dan satu bingkai dari preview 1 frame (`compose ... --preview 0 1`, lalu `ffmpeg -i preview.mp4 -frames:v 1 poster.png`). Jangan menjanjikan berkas cetak.
- Peringatan `fitur-tidak-didukung` bukan masalah hak. Itu berarti backend yang dipakai tidak menampilkan fitur yang diminta.
- Caption panjang dibungkus otomatis, tetapi periksa di layar tujuan.
- Remotion hanya mendukung foto. Footage memakai ffmpeg.
- Tanpa `--brand` dan `--direction`, shot tidak boleh memakai `caption` atau `asset_role`.
