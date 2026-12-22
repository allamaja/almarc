# Modul · bahan sendiri dan VO terkunci

Dipakai saat pengguna sudah punya klip, foto, atau rekaman suara.

## VO terkunci
VO final adalah acuan waktu. Jangan mempercepat, memotong, menimpa, atau menulis ulang. Ukur:
`python -B -m mof ukur vo.wav --target 30`

Hasil `status`: `sama`, `lebih-panjang`, atau `lebih-pendek` (toleransi 0,05 detik). Bila tidak sama dengan target, katakan selisihnya dan tawarkan dua opsi:
1. Video mengikuti panjang VO (misalnya 32 detik).
2. Tetap pada target dengan syarat VO direvisi dan disetujui pihak yang berwenang. Setelah revisi, ukur ulang.

Tunggu pilihan pengguna sebelum memotong atau merender. Isi `vo_duration_seconds` di `project.json` dengan hasil ukur: bila lebih besar dari `duration`, `validate` memberi galat.

## Inventaris klip
Untuk beberapa klip, mulai dari satu panggilan murah: `python -B -m mof ukur klip1.mp4 klip2.mp4`. Simpan durasi, dimensi, fps, jenis stream, kanal audio dan asal/hak setiap klip. Gunakan lagi inventaris selama sumber tetap sama. Cek frame representatif untuk crop atau pilihan shot. Bandingkan durasi dengan target; gunakan durasi aktual jika brief membebaskan timing. Tanyakan urutan hanya bila penting dan belum diputuskan.

## Intent audio dan bukti dialog
Ikuti brief: senyap, suara klip asli, VO, ambience/SFX, musik atau kombinasi. Bila keputusan diserahkan, pilih dan sebutkan singkat. Bila pilihan belum jelas dan akan mengubah hasil, tanyakan satu hal: “Suara asli klip perlu dipertahankan?” Rekaman pengguna atau TTS dapat ditawarkan bila tersedia dan diizinkan. Hormati VO terkunci.

Catat **audio** (stream ada/tidak; sudah didengar atau belum) terpisah dari **naskah**. Jika dialog penting, cek apakah teks acuan tersedia; dengarkan potongan terkait dan tinjau jeda bila bisa. Tandai naskah: terkonfirmasi oleh peninjau, indikasi ASR, perlu tinjauan, atau tidak diuji. Cocokkan dugaan frasa hilang atau variasi ejaan dengan sumber sebelum mengambil keputusan. Pertahankan suara asli sampai ada persetujuan untuk menghapus atau menggantinya.

Jalur footage `compose` membuat gambar tanpa audio sumber, lalu mencampur stem proyek. Untuk suara asli, petakan stream eksplisit di jalur kustom, pertahankan sinkronisasi dan periksa hasil decode terhadap sumber pada interval yang dipakai. Atau siapkan handoff. `--no-music` hanya meniadakan musik. Periksa master memakai `qc-master` dengan profil sesuai intent; keberadaan stream saja belum membuktikan dialog utuh atau enak didengar.

Jika kelengkapan dialog penting, pakai `align-id --cek-naskah` dengan bukti yang tersedia. Baca [cara menafsirkan laporan](../../docs/script-review.md) saat diperlukan.

### Bila perlu meninjau jeda
Pada salinan kerja, `python -B -m mof ukur klip.mp4 --jeda 0.25` menambahkan daftar interval audio rendah (detik) serta satu usulan rentang sumber dengan margin 0,25 detik. Margin dapat diganti. Jeda di tengah tetap utuh. Gunakan metadata biasa tanpa opsi ini untuk inventaris rutin. Gunakan kembali laporan selama sumber dan margin sama.

Usulan tepi berdasar level audio bisa mencakup napas, dialog pelan atau momen visual penting. Dengarkan dan lihat sekitar batas yang diusulkan bila memungkinkan. Untuk VO terkunci atau klip berdialog, minta persetujuan titik persis sebelum mengedit salinan. Tanpa audio, dengan beberapa stream audio, durasi tidak selaras, atau seluruh track senyap, tidak ada rentang yang diusulkan. Nilai null juga bisa berarti tepi sudah sesuai. `compose` tidak mengonsumsi usulan ini.

Bila grafis harus mengikuti kata tertentu, lihat [ekspor cue grafis](../../docs/graphic-cues.md).

## Informasi yang harus persis
Bila ada angka, URL, logo resmi atau instruksi presisi, ambil dari sumber yang disetujui. Pisahkan dari gambar generatif, simpan teks/logo dan perintah overlay yang bisa dirender ulang. Periksa satu still sebelum render mahal: cocokkan isi dengan acuan, lihat ukuran baca, tepi kanvas, wajah/tangan dan unsur utama yang perlu terlihat. Catat fakta tampil di `fakta.md` (`docs/fakta-tampil.md`); hanya manusia yang menandainya dikonfirmasi; revisi membatalkannya. Cukup tinjau manual; jika tidak bisa melihat, tandai untuk peninjau.

## Menyusun `project.json` dari klip
Alat tidak membuatnya otomatis. Tulis seperti ini (tanpa caption, jadi tidak perlu `--brand`):

```json
{"fps": 30, "duration": 10, "vo_duration_seconds": 10,
 "formats": {"portrait": [720, 1280]}, "audio": {"vo": "vo.wav"},
 "shots": [
  {"id": "k1", "start": 0, "end": 5, "kind": "footage", "asset": "klip1.mp4",
   "focus": {"portrait": [0.5, 0.5]}},
  {"id": "k2", "start": 5, "end": 10, "kind": "footage", "asset": "klip2.mp4"}
 ]}
```

Contoh ini 10 detik. Samakan `duration` dan `vo_duration_seconds` dengan VO terkunci. Aturan: shot berurutan tanpa celah, `start` dan `end` dalam detik, aset di dalam folder proyek. Klip lanskap dipotong ke vertikal menurut `focus` shot (x, y 0–1), yang menang atas `camera.focus` arah visual. Klip lebih pendek dari shot-nya membuat render gagal: pilih klip lain atau perpendek shot, jangan memperpanjang klip diam-diam.

## Bila total klip lebih panjang dari video
Contoh: enam klip 6 detik (36 detik) untuk video 30 atau 32 detik. Footage selalu diputar **dari awal** sumber, dan alat belum bisa memilih titik mulai di dalam klip. Panjang tiap shot menentukan seberapa banyak klip dipakai (dari awal sampai batas shot). Bagi durasi video ke shot (misalnya 32 detik dibagi enam shot) sehingga jumlahnya sama dengan `duration`, dan jelaskan kepada pengguna bahwa bagian akhir klip yang lebih panjang tidak terpakai. Bila pengguna ingin bagian tengah klip, katakan itu belum bisa dan minta klip dipotong lebih dulu dengan alat penyuntingan mereka. Gunakan urutan yang disepakati serta izin orang yang tampil (lihat `modul/hak-dan-etika.md`).

## Tanpa musik
Tambahkan `--no-music` pada `compose` bila tidak ada musik. VO dan stem ambience atau SFX tetap ikut.

## Subtitle
`mof` memvalidasi SRT (`--srt`), tidak membuatnya. Cocokkan dengan teks VO terkunci (`locked_text`) dan jangan mengubah kata-katanya.

## Hak
Catat hak tiap klip dan foto di `rights.json` (lihat `modul/hak-dan-etika.md`).
