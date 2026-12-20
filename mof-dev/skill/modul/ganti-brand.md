# Modul · berpindah brand atau divisi

Setiap brand punya profil, aset, warna, audio, kanal, dan persetujuan sendiri. Tidak ada yang boleh terbawa dari brand sebelumnya.

## Saat pengguna meminta pekerjaan untuk brand lain
1. Katakan bahwa kamu mulai dari profil brand baru dan tidak memakai apa pun dari brand sebelumnya.
2. Baca profil intake brand baru dari awal (`examples/brand-*.json` atau berkas dari pengguna). Jangan mengisi bagian yang kosong dari ingatan tentang brand lama.
3. Buat profil render di folder **baru**: `python -B -m mof profil dari-intake intake-baru.json FOLDER-BARU` (atau `mof baru FOLDER-BARU --intake intake-baru.json` bila membuat proyek sekaligus). Alat membaca satu berkas tiap kali dan tidak menyimpan keadaan.
4. Pilih arah dari intake yang baru: `python -B -m mof arah pilih intake-baru.json`.
5. `rights.json` untuk brand baru dibuat kosong oleh `profil dari-intake`. Isi sendiri per aset. Jangan menyalin dari proyek brand lama.

## Daftar periksa kebocoran (sebutkan hasilnya)
Bandingkan hasil dengan brand sebelumnya dan pastikan tidak terbawa:
- logo, nama, dan warna (`accent`, `ink`)
- daftar aset dan berkas visual
- kanal (poster atau video) dan format
- mode audio (senyap, VO, musik)
- persetujuan dan siapa yang menyetujui
- klaim yang perlu dicek, KPI, tone, dan audiens
- catatan hak aset

Tulis tiap elemen brand baru beserta asalnya (berkas dan bidang). Bila ada elemen yang kosong di profil baru, katakan kosong dan tanyakan, jangan diisi dari brand lama.

## Bila tidak bisa menjalankan perintah
Lakukan langkah yang sama dengan membaca berkas dan menulis profil sebagai teks. Katakan bahwa pemeriksaan kebocoran pada hasil render tidak bisa dibuktikan tanpa render.

## Satu hal yang sering terlewat
Profil intake (`brand-*.json`) bukan profil render. Warna dalam kata ("jingga") harus diterjemahkan ke kode RGB, dan itu perkiraan umum yang perlu dikonfirmasi dengan pemilik merek.
