# Mulai dari bahan yang sudah ada

Untuk diskusi, sampaikan tujuan dan siapa yang perlu dijangkau. Untuk edit, mulai dari klip, rekaman suara, atau urutan yang sudah disetujui. Jika ingin mengikuti gaya divisi, pilih satu profil dari examples atau buat salinan lokal. Panduan percakapan ada di AGENTS.md.

Dari folder ini, gunakan Python 3.9+ dengan pustaka standar. Pada Windows, ganti python dengan py -3 bila perlu. Daftar perintah di bawah adalah referensi per tugas, bukan urutan wajib onboarding. Agen memakai alat di lingkungannya sendiri dan memprioritaskan preview; pengguna biasa tidak perlu menjalankan semua tes.

```sh
python -B -m mof mulai diskusi --brand examples/brand-literasi.json
python -B -m mof mulai edit
python -B -m mof mulai animasi
python -B -m mof doctor --task editorial
python -B -m mof doctor --task video --json
python -B -m mof doctor --task remotion --project "." --json
python -B -m mof validate examples/timeline.json --srt examples/subtitles.srt --profile master
python -B -m unittest discover -s tests -v
python -B -m mof lingkungan
python -B -m mof baru "../proyek-pertama" --shot "Pesan pertama" --shot "Langkah kedua"
```

`lingkungan` melaporkan apa yang bisa dilakukan mesin ini dan apa yang perlu persetujuan untuk dipasang (hanya membaca). `baru` membuat proyek placeholder siap render.

Doctor melaporkan alat pada mesin tempat Python berjalan, bukan otomatis laptop pengguna. Deteksi alat bukan jaminan render; conformance dan suite tes adalah untuk investigasi teknis, bukan syarat produksi pertama. Status paket lokal menunjukkan keberadaan manifest. Kesiapan impor, browser dan render membutuhkan uji terpisah. Dalam chat tanpa eksekusi, buka file contoh, cek waktu akhir setiap shot terhadap awal shot berikutnya, lalu serahkan timeline, subtitle dan daftar aset ke editor untuk menjalankan perintah di atas.

## Format timeline

Gunakan fps berupa angka atau rasio seperti "30000/1001", duration atau duration_seconds untuk panjang video, vo_duration_seconds untuk panjang rekaman, frame_count untuk total frame. shots berisi id teks unik serta start/end absolut dalam detik. Hitung batas frame kumulatif dengan floor(detik × fps + 0,5). Awal termasuk, akhir eksklusif. start_frame, end_frame_exclusive dan frame_count per shot bersifat opsional. sfx[].at dihitung dari awal shot. frame adalah path gambar opsional relatif ke timeline.

Untuk scene berbasis kode, berikan scene dan scene_registry berupa pemetaan nama ke hasil uji impor lokal ("ok" bila berhasil). Draft memperingatkan scene TODO atau gagal. Master menahannya. Registri kosong berbeda dari registri yang belum diberikan. Pemeriksa memakai hasil yang diberikan editor. Subtitle SRT boleh melintasi batas shot. locked_text menyimpan transkrip acuan seluruh subtitle, dibandingkan setelah normalisasi spasi. Peringatan muncul untuk cue ≤100 ms atau baris lebih dari 40 karakter.

Dengan --json, errors menahan keputusan lanjut (exit 1), warnings memerlukan tinjauan, skipped mencatat keterbatasan. Exit 0 berarti seluruh pemeriksaan yang dijalankan bebas kesalahan. Tinjau aset, dengarkan VO, dan cek keterbacaan di layar tujuan sebelum menyetujui master.

## Bila FFmpeg gagal menampilkan teks (Fontconfig)

Pemetaan font yang sudah didukung oleh toolkit bisa membantu tanpa pemasangan ulang: pada **salinan profil proyek**, tambahkan `"fonts": {"Sans": "arial.ttf"}` bila keluarga yang dipakai adalah Sans dan font Arial benar-benar tersedia serta diizinkan. Bila arah visual menetapkan `type.font`, gunakan nama keluarga itu sebagai kunci. Toolkit membaca file dari `MOF_FONT_DIR` atau folder `Fonts` di bawah `WINDIR` pada Windows. Gunakan nama file TTF/OTF, bukan path penuh. Untuk OS lain, arahkan `MOF_FONT_DIR` hanya pada proses render ke direktori font terpasang yang diizinkan.

Uji preview pendek dengan profil tersebut dan periksa teks benar-benar terlihat. Jangan mengubah konfigurasi sistem global atau menurunkan standar QC. Jika masih gagal, catat galat dan tawarkan metode lain. Pemetaan ini bukan bukti bahwa conformance yang gagal telah diperbaiki; kasus Windows/FFmpeg 9.1 dengan Fontconfig belum direproduksi secara independen.

## Rujukan lebih lanjut

Panduan agen dan skill: `skill/SKILL.md` (mulai dari sini bila kamu agen). Catatan teknis tiap sprint (perintah, aturan, batas): `docs/catatan-pengembangan.md`. Kontrak backend: `docs/backend-contract.md`. Catatan hak aset: `docs/rights.md`. Dokumen-dokumen itu rujukan: baca hanya bagian yang dibutuhkan.
