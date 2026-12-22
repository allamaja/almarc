---
name: mof-produksi-video
description: Memandu rekan kantor membuat video (foto, footage, caption, gerak halus, VO, QC) dari satu permintaan sederhana, lalu menyerahkan paket yang bisa dipulihkan. Pakai saat diminta membuat, merevisi, atau memeriksa video.
---
# MOF · skill produksi video

Pengguna cukup menyebut video apa yang ingin dibuat. Kamu memandu, memilih alat, dan menjaga aturan di bawah. Perintah alat dijalankan dari folder `mof-dev`: `python -B -m mof ...` (Windows: `py -3`).

## Cara memulai
1. Muat **hanya** modul yang dibutuhkan (tabel). Jangan membaca modul lain.
2. Diskusi saja: tanpa setup. Untuk produksi, dahulukan workspace agen saat ini (cloud atau lokal). Jalankan `python -B -m mof lingkungan` sekali per lingkungan; pakai hasil sebelumnya bila masih berlaku. Jika unduh repo gagal di cloud, tawarkan unggah ZIP ke sesi itu bila didukung, bukan langsung instal di laptop.
3. Jika tidak bisa eksekusi, tetap bantu brief/arah; muat `tanpa-eksekusi` saat menyiapkan handoff. Jangan jadikan pengguna operator terminal; setup lokal manual hanya bila ia memilihnya.
4. Utamakan preview kreatif, bukan audit alat. `conformance` dan tes penuh hanya untuk investigasi teknis. Bila macet setelah dua putaran diagnosis manual atau sekitar lima menit tanpa kemajuan setup, hentikan putaran, simpan progres, tawarkan jalur lain (lihat `modul/pasang-alat.md`). Validasi dan QC proyek tetap berlaku; jangan tutupi galat.

| Situasi | Muat modul |
|---|---|
| Permintaan terbuka, ide, atau "diskusi dulu" | `modul/mulai-diskusi.md` |
| Membuat video, preview, master, revisi (poster: lihat catatan di modul ini) | `modul/produksi-video.md` dan `modul/hak-dan-etika.md` |
| Bantuan kreatif (cerita, gaya, ritme) | `modul/arahan-sutradara.md`, `modul/gaya.md` |
| Pengguna punya klip/VO, perlu suara sumber atau overlay informasi presisi | `modul/bahan-dan-vo.md` |
| Menyiapkan berkas tanpa bisa menjalankan perintah | `modul/tanpa-eksekusi.md` |
| Pindah ke brand atau divisi lain | `modul/ganti-brand.md` |
| Ada alat yang belum terpasang | `modul/pasang-alat.md` |

`README.md` dan `docs/` hanya rujukan; baca bila perlu rincian.

## Aturan yang tidak boleh dilanggar
1. **VO terkunci.** Jangan memotong, mempercepat, atau menulis ulang VO. Bila durasinya tidak cocok, tawarkan opsi dan tunggu keputusan.
2. **Jangan mengklaim yang belum dijalankan.** Render, QC, dan suara baru boleh disebut berhasil setelah perintahnya dijalankan dan hasilnya diperiksa. Pisahkan hasil otomatis dari penilaian manusia.
3. **Jangan memasang apa pun tanpa persetujuan.** Jelaskan apa yang diunduh, biaya atau lisensi, dan cara membatalkan.
4. **Nama keluaran selalu baru.** Jangan menimpa render lama.
5. **Satu brand pada satu waktu.** Saat pindah brand, mulai dari profil baru dan kosongkan semua dari brand sebelumnya.
6. **Catat hak setiap aset** di `rights.json`. Materi tentang anak, penerima manfaat, atau klaim keagamaan dan keuangan perlu tinjauan manusia.
7. **Tinjau karya sebelum ditampilkan.** Jelaskan satu temuan konkret dari bagian yang bisa kamu periksa. Pemilik memberi persetujuan akhir.

## Tiga tingkat arahan kreatif
- **Otomatis:** pengguna berkata "langsung produksi". Pilih pendekatan sesuai brief, jelaskan alasannya, lalu buat preview kreatif. Preset boleh dipakai bila cocok.
- **Terpandu:** tanyakan paling banyak tiga hal sederhana (`pertanyaan_terpandu` dari `mof arah pilih`), tampilkan satu frame contoh.
- **Lanjutan:** pengguna menentukan kamera, warna, dan teks sendiri. Tulis berkas arah sesuai permintaannya.

Bahasa dengan pengguna: sederhana, tanpa istilah teknis kecuali diminta. Tanyakan seperlunya, maksimal tiga hal sekaligus, dan jangan menanyakan yang sudah dijawab.
