# Mulai dari bahan yang sudah ada

Untuk diskusi, sampaikan tujuan dan siapa yang perlu dijangkau. Untuk edit, mulai dari klip, rekaman suara, atau urutan yang sudah disetujui. Jika ingin mengikuti gaya divisi, pilih satu profil dari examples atau buat salinan lokal. Panduan percakapan ada di AGENTS.md.

Dari folder ini, gunakan Python 3.9+ dengan pustaka standar. Pada Windows, ganti python dengan py -3 bila perlu.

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

Doctor melaporkan alat pada mesin tempat Python berjalan. Status paket lokal menunjukkan keberadaan manifest. Kesiapan impor, browser dan render membutuhkan uji terpisah. Dalam chat tanpa eksekusi, buka file contoh, cek waktu akhir setiap shot terhadap awal shot berikutnya, lalu serahkan timeline, subtitle dan daftar aset ke editor untuk menjalankan perintah di atas.

## Format timeline

Gunakan fps berupa angka atau rasio seperti "30000/1001", duration atau duration_seconds untuk panjang video, vo_duration_seconds untuk panjang rekaman, frame_count untuk total frame. shots berisi id teks unik serta start/end absolut dalam detik. Hitung batas frame kumulatif dengan floor(detik × fps + 0,5). Awal termasuk, akhir eksklusif. start_frame, end_frame_exclusive dan frame_count per shot bersifat opsional. sfx[].at dihitung dari awal shot. frame adalah path gambar opsional relatif ke timeline.

Untuk scene berbasis kode, berikan scene dan scene_registry berupa pemetaan nama ke hasil uji impor lokal ("ok" bila berhasil). Draft memperingatkan scene TODO atau gagal. Master menahannya. Registri kosong berbeda dari registri yang belum diberikan. Pemeriksa memakai hasil yang diberikan editor. Subtitle SRT boleh melintasi batas shot. locked_text menyimpan transkrip acuan seluruh subtitle, dibandingkan setelah normalisasi spasi. Peringatan muncul untuk cue ≤100 ms atau baris lebih dari 40 karakter.

Dengan --json, errors menahan keputusan lanjut (exit 1), warnings memerlukan tinjauan, skipped mencatat keterbatasan. Exit 0 berarti seluruh pemeriksaan yang dijalankan bebas kesalahan. Tinjau aset, dengarkan VO, dan cek keterbacaan di layar tujuan sebelum menyetujui master.

## Rujukan lebih lanjut

Panduan agen dan skill: `skill/SKILL.md` (mulai dari sini bila kamu agen). Catatan teknis tiap sprint (perintah, aturan, batas): `docs/catatan-pengembangan.md`. Kontrak backend: `docs/backend-contract.md`. Catatan hak aset: `docs/rights.md`. Dokumen-dokumen itu rujukan: baca hanya bagian yang dibutuhkan.
