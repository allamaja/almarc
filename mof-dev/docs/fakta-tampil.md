# Daftar fakta yang tampil

Dipakai hanya bila video memuat fakta yang harus persis: angka, nominal, URL, email, kontak, nomor rekening, nama program atau lembaga, klaim, atau logo resmi. Video tanpa fakta seperti itu tidak memerlukan daftar ini. Daftar ini bukan alat dan tidak menghalangi render.

## Apa yang dibuktikan, apa yang tidak
Daftar membuktikan bahwa teks yang tampil sama dengan yang tercatat dan bahwa seseorang bertanggung jawab atas sumbernya. Daftar **tidak** membuktikan bahwa isinya benar: nomor rekening yang salah di sumber akan lolos. Katakan itu kepada pengguna.

## Di mana teks bisa tampil
1. `caption` pada shot di `project.json`: bisa dibaca dan dicocokkan langsung.
2. Label grafis pada cue (`docs/graphic-cues.md`).
3. Teks di dalam gambar aset (foto, ilustrasi, logo): tidak bisa dibaca dari berkas teks. Perbesar satu still dan baca dengan mata, atau tandai `tidak-diuji`.

Kotak overlay hanya memuat posisi dan warna, tanpa teks.

## Format (berkas `fakta.md` di folder proyek, tabel biasa)

| Fakta (persis seperti tampil) | Sumber | Tampil di | Jenis teks | Status | Peninjau |
|---|---|---|---|---|---|
| Yayasan Contoh | Surat pengurus, 3 Jan | shot1, 0–2 dtk | caption | dikonfirmasi-manusia | nama peninjau |
| 0000-000-000 a.n. Yayasan Contoh | (belum ada) | shot4, 16–20 dtk | caption | belum-dikonfirmasi | |

- **Fakta:** tulis persis seperti di layar, termasuk tanda baca dan spasi.
- **Sumber:** dokumen atau orang yang menyetujui. Tulis `(belum ada)` bila belum ada; jangan mengisi dari ingatan atau menebak.
- **Tampil di:** id shot dan rentang detik dari `project.json`.
- **Status:** `dikonfirmasi-manusia`, `belum-dikonfirmasi`, atau `tidak-diuji` (misalnya teks di dalam gambar yang belum dilihat).
- **Peninjau:** nama manusia yang memeriksa fakta terhadap sumber. Wajib bila status `dikonfirmasi-manusia`.

## Aturan
- **Agen tidak pernah mengisi `dikonfirmasi-manusia` atau nama peninjau.** Hanya manusia yang memeriksa sumber yang boleh menulisnya. Agen mengisi kolom lain dan menandai sisanya `belum-dikonfirmasi`.
- Bahan yang masih isian contoh ("Produk Contoh", nomor contoh) dicatat sebagai `belum-dikonfirmasi` dengan sumber `(belum ada)`.
- Setelah revisi, setiap baris yang teksnya, shot, atau waktunya berubah kembali menjadi `belum-dikonfirmasi`.
- Cocokkan tabel dengan `caption` aktual di `project.json` sebelum menyerahkan hasil, lalu sebutkan baris yang belum dikonfirmasi.

## Menyerahkan
`mof paket` hanya mengemas daftar berkas tertentu (proyek, profil, aset, audio, `rights.json`), dan `mof pulih` menolak arsip yang memuat berkas di luar manifes. Jadi jangan memasukkan `fakta.md` ke folder atau ZIP paket. Serahkan sebagai berkas terpisah di samping paket, atau tempel tabelnya ke pesan serah terima.
