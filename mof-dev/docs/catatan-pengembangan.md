# Catatan pengembangan per sprint

Rujukan teknis rinci untuk tiap sprint, dari yang terbaru. Dipindahkan dari README agar README tetap singkat.

### Sprint 10 · Skill, deteksi lingkungan, dan onboarding

Folder `skill/` berisi `SKILL.md` (berkas masuk, di bawah 4 KB) dan tujuh modul di `skill/modul/` yang dimuat sesuai kebutuhan: diskusi, produksi video, bahan dan VO terkunci, hak dan etika, chat tanpa eksekusi, ganti brand, dan pemasangan alat. Agen tidak perlu membaca semuanya. Bila memakai agen yang mendukung skill, arahkan ke `skill/SKILL.md`. Untuk agen lain, teks pendek yang bisa disalin ke berkas instruksinya ada di `skill/ENTRI-AGEN.md` (belum diuji pada agen selain yang tercatat di laporan).

```sh
python -B -m mof lingkungan
python -B -m mof profil dari-intake examples/brand-kebun.json ../brand-kebun
python -B -m mof arah daftar
python -B -m mof arah pilih examples/brand-kebun.json --simpan ../brand-kebun/arah/pilihan.json
python -B -m mof compose project.json keluaran-baru.mp4 --format portrait --brand profil/profile.json --direction arah/pilihan.json --backend auto
```

- `lingkungan` hanya membaca: melaporkan backend yang bisa dipakai, apa yang belum ada, dan perintah pemasangan yang perlu persetujuan manusia (apa yang diunduh, lisensi, cara membatalkan). Alat tidak pernah menjalankan pemasangan, dan tes pengaman memeriksanya.
- `--backend auto` memilih Remotion bila arah visual meminta gerak, semua shot foto, dan Remotion siap. Selain itu ffmpeg, dengan alasan tertulis di laporan (`alasan_backend`).
- `baru --intake intake.json` membuat proyek placeholder dengan profil render dari intake merek itu (bukan profil contoh), dan mencetak `perlu_keputusan`. `--detik` harus bilangan bulat.
- `profil dari-intake` membuat profil render dari profil intake tanpa mengarang logo atau aset, dan membuat `rights.json` kosong untuk merek itu. Kata warna Indonesia diterjemahkan ke kode RGB perkiraan, dan hal yang perlu diputuskan manusia ada di `perlu_keputusan`. Tiap panggilan membaca satu berkas dan tidak menyimpan keadaan, sehingga pergantian brand tidak membawa sisa brand sebelumnya.
- `arah pilih` menyarankan satu preset dan dua alternatif dari profil intake dengan aturan yang tertulis di `mof/arah.py` (kanal gambar diam atau video, kata edukasi atau cerita). Itu titik awal, bukan penilaian artistik. Preset ada di `presets/arah/`.

### Sprint 9 · Backend Remotion dan gerak

`compose` memakai backend FFmpeg secara bawaan. Backend kedua berbasis Remotion dipilih dengan `--backend remotion`. Keduanya mengikuti kontrak `docs/backend-contract.md` dan diuji dengan `python -B -m mof conformance --backend remotion`.

```sh
python -B -m mof compose project.json keluaran-baru.mp4 --format portrait --brand profil/profile.json --direction arah/gerak.json --backend remotion
```

Pemasangan Remotion terpisah dan **mengunduh paket**, jadi perlu persetujuan pemakai: jalankan `npm install` di folder `backends/remotion` (butuh Node.js). Tanpa itu, backend memberi pesan yang menjelaskan langkahnya. Di Windows, taruh folder `mof-dev` di path yang pendek (usahakan di bawah sekitar 120 karakter, misalnya `C:\mof`). Remotion memanggil browser di dalam `node_modules` dan path penuhnya dibatasi 260 karakter. Pada path 266 karakter render gagal dengan pesan `spawn ... ENOENT`, sedangkan pada 250 karakter berhasil. Backend menambahkan petunjuk bila ia mengenali kegagalan ini. Backend Remotion mendukung foto saja (footage ditolak dengan pesan jelas) dan fps bilangan bulat. Bundel komposisi dibuat sekali per versi source dan disimpan di folder sementara (`mof-remotion-bundles`), sehingga render berikutnya tidak membundel ulang. Audio, loudness, QC, paket, dan catatan hak memakai kode yang sama dengan backend FFmpeg.

**Gerak** dinyatakan di berkas arah visual:

```json
{"camera": {"drift": {"zoom_to": 1.12, "focus_to": [0.42, 0.48]}}, "type": {"reveal": "fade"}}
```

`camera.drift` menggeser zoom dan titik fokus dengan percepatan halus selama tiap shot. `type.reveal: "fade"` memunculkan caption perlahan. Backend FFmpeg tidak mendukung keduanya: ia tetap merender gambar diam dan memberi peringatan `fitur-tidak-didukung` di laporan, bukan mengabaikan permintaan secara diam-diam. Nilai yang salah ditolak oleh kedua backend.

**Caption panjang** dibungkus ke beberapa baris oleh kedua backend dengan perkiraan lebar huruf (bukan pengukuran font), sehingga tetap berada di dalam kanvas. Estimasinya sengaja agak lebar. Periksa hasilnya pada layar tujuan.

Perbedaan antar backend yang diketahui: `grade` di Remotion memakai filter CSS yang mendekati `eq` FFmpeg tetapi tidak identik, dan keluarga font bawaan (`Sans`) memakai font sistem browser, bukan konfigurasi font FFmpeg. Jangan mengharapkan piksel yang sama antar backend. `mof baru --tekstur` membuat gambar placeholder bermotif agar gerak kamera terlihat.

### Sprint 7 · Dari permintaan sederhana ke preview dan paket serah terima

Tiga jalur memakai berkas yang sama. Semua contoh bersifat sintetis.

```sh
python -B -m mof baru "D:/kerja/proyek-pertama" --shot "Pilah dari meja kerja" --shot "Satu kotak untuk kertas"
python -B -m mof compose D:/kerja/proyek-pertama/project.json preview.mp4 --format landscape --brand D:/kerja/proyek-pertama/profil/profile.json --direction D:/kerja/proyek-pertama/arah/dasar.json --preview 0 30
python -B -m mof paket D:/kerja/proyek-pertama/project.json D:/kerja/paket-serah --brand D:/kerja/proyek-pertama/profil/profile.json --direction D:/kerja/proyek-pertama/arah/dasar.json
python -B -m mof pulih D:/kerja/paket-serah.zip D:/kerja/pemulihan
```

`baru` menulis gambar polos, VO placeholder berupa nada, `project.json`, profil dan arah visual tanpa memanggil FFmpeg. Ganti bahan itu dengan bahan sendiri. `paket` menyalin hanya berkas yang dirujuk, menulis `MANIFEST.sha256` dan `HANDOFF.md`, memindai berkas teks untuk kata kunci rahasia, path lokal dan email, serta penanda EXIF pada JPEG, lalu membuat ZIP. Isi temuan tidak ditampilkan. Kode keluar 2 berarti ada temuan yang perlu ditinjau. `pulih` memeriksa path arsip dan hash, memvalidasi timeline, lalu memindahkan hasil ke folder baru. Bila gagal, tidak ada folder tersisa. Pemindaian bukan pemeriksaan lisensi atau izin aset.

`compose` kini menolak shot yang memakai `caption` atau `asset_role` tanpa `--brand` dan `--direction`. Sebelumnya teks itu hilang tanpa peringatan.

**Chat tanpa shell.** AI tanpa eksekusi dapat menulis empat berkas teks untuk disalin editor, lalu memberi daftar perintah di atas. Keempatnya sama dengan hasil `baru`: `project.json` (fps, duration, formats, audio, shots dengan id, start, end, kind, asset_role, caption), `profil/profile.json` (nama, assets, audio_mode, ink, accent, font), `arah/dasar.json` (camera, grade, type), dan `rights.json` (catatan hak tiap aset, lihat `docs/rights.md`). Jangan menyatakan render berhasil atau gambar terbaca sebelum editor menjalankan perintah dan memeriksa hasilnya. Penulisan empat berkas ini diuji: berkas yang ditulis agen dalam mode chat tanpa eksekusi dapat divalidasi dan dirender apa adanya.

**Dua jenis profil bernama "brand".** `examples/brand-*.json` adalah profil intake: deskripsi singkat divisi (tujuan, audiens, kanal, tone, warna dalam kata, klaim yang perlu dicek, persetujuan). Dipakai oleh `mof mulai --brand` dan oleh fasilitator untuk memahami kebutuhan. Itu **bukan** profil render. Profil render adalah `profil/profile.json` dengan bidang `nama`, `assets`, `audio_mode` (`silent`, `voice`, atau `mix`), `ink` dan `accent` (enam digit RGB, misalnya `FFFFFF`), `font`, dan opsional `fonts` serta `character`. Warna dalam kata seperti "jingga" harus diterjemahkan ke kode RGB oleh pengguna atau fasilitator, dan itu keputusan visual yang sebaiknya ditanyakan.

Contoh pemetaan font di `profil/profile.json` (nama keluarga ke nama berkas font yang terpasang dan diizinkan pengguna):

```json
{"font": "Judul", "fonts": {"Judul": "NamaFont-Bold.ttf"}}
```

**Mengukur bahan sebelum menyusun timeline.** `python -B -m mof ukur vo.wav --target 30` mencetak durasi dan stream, lalu menyatakan `sama`, `lebih-panjang`, atau `lebih-pendek` terhadap target (toleransi 0,05 detik). VO final tidak diubah oleh alat ini. Isi `vo_duration_seconds` di `project.json` dengan hasil ukur itu. Bila nilainya lebih besar dari `duration`, `validate` memberi galat (tanpa bidang itu, pemeriksaan ini dilewati), sehingga pilihannya adalah memperpanjang video atau meminta revisi VO yang disetujui.

**Nama profil QC.** `qc-master --profile senyap` untuk master tanpa track audio, `--profile bersuara` untuk master dengan satu atau lebih track audio.

### Sprint 6 · Membandingkan arah visual

Gunakan satu manifest brief untuk ketiga percobaan. Simpan teks caption pada shot, lalu tunjuk aset visual dengan asset_role. Profil brand memetakan peran itu ke berkas di folder profil. Path stem bersama tetap relatif ke folder brief. Pilih --brand dan --direction bersama. Mode audio profil silent menghasilkan video senyap, voice memakai VO saja, dan mix memakai stem pilihan seperti pada Sprint 5.

```sh
python -B -m mof compose brief.json frame-poster.mp4 --format landscape --preview 12 13 --brand jejak/profile.json --direction examples/directions/poster.json
python -B -m unittest discover -s tests -p test_creative.py -v
```

Berkas direction mengendalikan focus dan zoom kamera statis, brightness, contrast, saturation, ukuran dan posisi teks, pilihan keluarga font, serta penampilan karakter opsional. Caption dan waktu shot tetap di brief. Buat berkas direction lain untuk menguji arah baru. Profil menyimpan nama, assets, font, ink, accent, audio_mode dan path character opsional. Pemetaan fonts opsional menunjuk nama berkas font terpasang yang diizinkan pengguna. CLI membaca MOF_FONT_DIR atau folder Fonts Windows. Tanpa pemetaan berkas, pemilihan keluarga mengikuti konfigurasi font FFmpeg lokal.

### Sprint 5 · Produksi media campuran

Simpan project.json dan semua sumber di satu folder. Gunakan timeline dari Sprint 1, lalu tambahkan bidang di bawah. Untuk mencoba tanpa bahan sendiri, jalankan `mof baru` atau tes komposisi yang membuat seluruh sumber sintetis di folder sementara.

| Bidang | Isi |
|---|---|
| formats | Objek dengan portrait dan landscape, masing-masing berisi [lebar, tinggi] piksel genap |
| audio | Path relatif untuk vo dan stem pilihan music, ambience, sfx |
| shots[].asset dan kind | Path relatif dan jenis footage atau photo. Footage diputar dari awal sumber pada tiap shot dan harus cukup panjang. |
| shots[].focus | Objek opsional per orientasi berisi [x,y] dalam rentang 0–1. Sumber mengisi kanvas, lalu dipotong menurut fokus. Fokus shot untuk orientasi itu menang atas `camera.focus` di berkas direction; `camera.focus` hanya nilai bawaan bagi shot yang tidak menyetelnya, dan [0.5, 0.5] bila keduanya tidak ada. |
| shots[].overlays | Objek per orientasi berisi daftar kotak grafis. Setiap kotak memiliki rect berupa [x,y,lebar,tinggi] relatif ke kanvas dan color berupa enam digit RGB. |

```sh
python -B -m mof compose project.json potret.mp4 --format portrait
python -B -m mof compose project.json lanskap-vo.mp4 --format landscape --no-music
python -B -m mof compose project.json cuplikan.mp4 --format portrait --preview 13 37
python -B -m unittest discover -s tests -p test_composition.py -v
```

Preview visual menghitung frame mulai dari nol, menyertakan awal dan mengecualikan akhir. Preview bekerja langsung dari sumber dan dapat melintasi cut. Untuk pemeriksaan suara, gunakan master lengkap. Jalur --no-music tetap menyertakan VO dan stem ambience atau SFX bila diberikan. Render memakai FFmpeg lokal dan mixer dua tahap Sprint 3. Gunakan nama keluaran baru. Untuk memulihkan proyek, ekstrak arsip sumber ke folder baru dan render manifest relatif dari sana.

### Sprint 4 · Timing kata bahasa Indonesia

```sh
python -B -m mof align-id examples/alignment/timeline.json --words examples/alignment/words.json > prediction.json
python -B -m mof score-align prediction.json examples/alignment/reference.json
python -B -m mof align-id timeline.json --audio narasi.wav --model folder-model-lokal
```

Tambahkan recording_id yang sama pada timeline, bukti kata, dan anotasi acuan. Isi vo atau line per shot dengan teks tampilan. Berikan pelafalan nama atau singkatan yang diperlukan melalui pronunciations, misalnya {"BI":"be i"}. Nominal Rp12.500 dicocokkan sebagai satu token tampilan terhadap frasa “dua belas ribu lima ratus rupiah”. Nama tetap dicocokkan utuh. Kasus pelafalan alternatif memerlukan alias proyek.

Mode audio memakai FFmpeg dan faster-whisper CPU dengan model CTranslate2 lokal lengkap. Alternatifnya, impor words dengan text, start dan end dalam detik sejak awal master. Tambahkan source bernilai manual untuk penanda editor. Tanpa audio atau words, seluruh waktu kata diestimasi. Data lintas shot hanya menjadi jangkar bila seluruh intervalnya berada dalam satu shot. Pencocokan berurutan mempertahankan pengulangan. Pengulangan dengan bukti hilang dapat ambigu dan perlu ditinjau.

Output beats mempertahankan rentang shot. Status recognized berarti kata cocok dengan bukti pengenal, estimated berarti interval diinterpolasi, manual berarti memakai batas editor, unresolved berarti tidak ada ruang waktu. Persentase estimated mencakup kata tampilan yang diinterpolasi.

Untuk benchmark manusia, tandai batas awal dan akhir dari rekaman yang sama secara independen tanpa melihat prediksi. Gunakan struktur examples/alignment/reference.json dengan kind bernilai human dan provenance berisi asal anotasi. Identifikasi setiap kata dengan shot dan index berbasis satu; acuan parsial diterima. score-align melaporkan jumlah kata yang dinilai dan yang dikecualikan, median galat absolut serta P95 nearest-rank dalam milidetik untuk awal, akhir dan gabungan. Prediksi manual dan unresolved dikecualikan. Contoh yang disertakan menggunakan waktu sintetis.

### Sprint 3 · Mix audio

Dari folder produk, jalankan dengan FFmpeg dan FFprobe di PATH:

```sh
python -B -m mof mix-audio gambar.mp4 hasil.mp4 --vo narasi.wav
python -B -m mof mix-audio gambar.mp4 hasil-musik.mp4 --vo narasi.wav --ambience ruang.wav --sfx efek.wav --music musik.wav --lufs -15 --peak -1
```

Siapkan setiap stem dengan level kreatif dan posisi waktu yang diinginkan, termasuk jeda awal untuk efek yang masuk belakangan. Setiap berkas stem harus memiliki tepat satu stream audio. Hapus opsi --music untuk versi tanpa musik. Audio bawaan gambar digantikan oleh mix baru. Stream video disalin. Stem pendek mendapat tambahan hening di akhir. Stem yang lebih panjang dari video menahan proses agar isi tidak terpotong.

VO mengendalikan penurunan level gabungan ambience dan musik. SFX masuk lewat jalur tersendiri. Premix float stereo 48 kHz diukur, lalu parameter hasil pengukuran dipakai pada lintasan loudnorm kedua. MP4 AAC diukur ulang dengan toleransi ±0,5 LU dari target dan batas true peak yang dipilih. Target peak sebelum encode memiliki cadangan 0,5 dB. Jika pemeriksaan akhir gagal, periksa laporan, sesuaikan dinamika stem atau brief loudness, lalu ulangi. File keluaran memerlukan nama baru pada filesystem yang mendukung hard link. Dengarkan opening pada perangkat tujuan untuk memeriksa artikulasi, masuknya ambience dan pemulihan musik setelah ucapan.

### Sprint 2 · QC visual dan master

Jalankan dari folder produk dengan FFmpeg dan FFprobe di PATH. Periksa ketersediaannya lewat `python -m mof doctor --task video`. Untuk klip tanpa track audio pilih senyap. Untuk master dengan satu atau lebih track audio pilih bersuara.

```sh
python -B -m mof qc-master hasil.mp4 timeline.json --profile bersuara --sheet inspeksi.html
python -B -m unittest discover -s tests -v
```

Perintah mencetak JSON. Kode keluar 0 berarti pemeriksaan otomatis bersih, 1 berarti gagal, dan 2 berarti ada bagian yang perlu ditinjau. Master harus memiliki satu stream video utama. Pemeriksaan mencocokkan jumlah frame serta timestamp presentasi dengan grid fps timeline hingga setengah tick. Awal dan durasi tiap stream memiliki toleransi satu frame. Metadata waktu yang hilang menahan hasil.

Untuk tiap shot, isi label (atau title) dan transition bila tersedia. Lembar HTML mandiri memperlihatkan awal, tengah dan akhir shot sehingga frame di dua sisi cut dapat diperiksa berurutan. Untuk label terpanjang menurut jumlah karakter, label_at menentukan waktu absolut dalam detik saat teks terlihat. Tanpa label_at digunakan awal shot. Pemilihan label menggunakan metadata editor. Cocokkan dengan teks pada gambar.

Interval hitam minimal 0,2 detik dan freeze minimal 0,5 detik memicu tinjauan. Untuk tiap track audio, periksa jeda minimal 0,5 detik pada −50 dB, loudness terintegrasi di luar −16 hingga −14 LUFS, dan true peak di atas −1 dBTP. Nilai ini acuan awal untuk menandai temuan. Tinjau fade, gambar diam dan jeda yang disengaja, lalu dengarkan opening dan cek sinkronisasi VO di perangkat tujuan. Jika proses gagal, baca errors sebelum menggunakan lembar inspeksi dari eksekusi sebelumnya.

Tes media membuat master sintetis sementara dengan filter lavfi dan drawtext, encoder libx264 dan AAC. Jika kedua executable tidak tersedia, unittest menandai tes media sebagai dilewati.

Sprint 1 menambahkan pemeriksaan lokal dan contoh sintetis mandiri. Konsep modul mengikuti MOF 1.1 dan MRI 1.0. Implementasi Python dan contoh ditulis untuk sprint ini. Lisensi distribusi, engine default dan dukungan platform masih menunggu keputusan pemilik.
