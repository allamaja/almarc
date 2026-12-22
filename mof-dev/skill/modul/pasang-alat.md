# Modul · memasang alat dengan persetujuan

Pasang alat hanya bila diperlukan untuk permintaan pengguna, dan hanya setelah pengguna menyetujui. `mof lingkungan` tidak memasang apa pun. Ia hanya melaporkan.

## Langkah
1. Pakai hasil `python -B -m mof lingkungan` yang sudah ada bila masih berlaku. Bedakan alat di cloud dan komputer pengguna; jangan beralih tempat eksekusi tanpa alasan dan pilihan pengguna. Baca `bisa`, `belum`, dan `perlu_persetujuan` sesuai brief, bukan sebagai daftar instalasi.
2. Katakan dalam bahasa biasa apa yang bisa dibuat sekarang dan apa yang belum. Contoh: "FFmpeg tersedia; kita coba animasi sederhana dengan alat yang ada. Remotion bersifat opsional."
3. Bila kebutuhan pengguna bisa dipenuhi tanpa pemasangan, **jangan menawarkan pemasangan**. Gerak adalah tambahan, bukan syarat.
4. Bila pemasangan memang diperlukan, untuk setiap item di `perlu_persetujuan` sampaikan empat hal sebelum meminta persetujuan:
   - **Apa yang diunduh dan dari mana** (kolom `unduhan`, `perintah`, `folder`).
   - **Biaya atau lisensi** (kolom `lisensi`). Remotion gratis untuk individu dan nonprofit, dan pengguna perlu memastikan entitasnya memenuhi syarat.
   - **Di mana terpasang:** di komputer pengguna atau di lingkungan cloud milikmu. Katakan yang mana.
   - **Cara membatalkan** (kolom `batal`).
5. Minta persetujuan secara eksplisit untuk item itu saja. Persetujuan untuk satu alat tidak berlaku untuk alat lain.
6. Bila pengguna setuju dan kamu bisa menjalankan perintah, jalankan **persis** perintah yang sudah disetujui. Bila tidak bisa, jangan menyerahkan rangkaian perintah secara otomatis. Tawarkan handoff atau lingkungan siap produksi; hanya bila pengguna memilih setup lokal, berikan satu langkah yang diperlukan, dalam satu baris bila memakai PowerShell. Gunakan ZIP yang sudah diekstrak; tidak perlu Git untuk itu.
7. Cek ulang hanya komponen yang berubah dan laporkan hasilnya. Uji preview singkat sesuai brief sebelum merender panjang; audit backend penuh bukan prasyarat pengguna biasa.

## Bila macet
- Setelah dua putaran diagnosis manual yang gagal atau sekitar lima menit tanpa kemajuan setup, akhiri putaran. Jangan ulangi instalasi yang sudah berhasil. Laporkan yang tersedia, satu kendala spesifik, dan pilihan: pakai metode lain di lingkungan yang sama, pindah dengan handoff, atau lanjutkan diagnosis jika pengguna memang menginginkannya.
- Pertahankan validasi/QC proyek. Kegagalan conformance yang diketahui tetap dicatat; jalur render alternatif harus diuji sendiri, tidak dianggap memperbaiki kontrak.
- Fontconfig/drawtext: bila render teks gagal karena pemilihan keluarga font, coba font TTF/OTF terpasang yang diizinkan melalui pemetaan `fonts` di salinan profil proyek (lihat README toolkit). Uji satu frame dan klip pendek. Jangan instal ulang FFmpeg atau mengubah konfigurasi global sebagai langkah pertama. Jika tetap gagal, gunakan metode kreatif lain atau serahkan diagnosis backend kepada pengembang.

## Tidak boleh
Memasang diam-diam, memasang "sekalian" alat yang tidak diminta, menghubungkan akun, memakai layanan berbayar, atau mengunduh model besar tanpa persetujuan.

## Catatan Windows
- Taruh `mof-dev` di path pendek (misalnya `C:\mof`). Path penuh ke browser Remotion dibatasi 260 karakter. `mof lingkungan` memberi tahu bila risikonya ada.
- Setelah memasang Node atau FFmpeg, buka terminal baru agar PATH diperbarui.

## Bila pengguna menolak
Lanjutkan dengan alat yang benar-benar tersedia, atau brief/handoff bila tidak bisa render. Katakan batasnya. Jangan mendesak.
