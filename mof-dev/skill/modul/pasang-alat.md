# Modul · memasang alat dengan persetujuan

Pasang alat hanya bila diperlukan untuk permintaan pengguna, dan hanya setelah pengguna menyetujui. `mof lingkungan` tidak memasang apa pun. Ia hanya melaporkan.

## Langkah
1. Jalankan `python -B -m mof lingkungan`. Baca `bisa`, `belum`, dan `perlu_persetujuan`.
2. Katakan dalam bahasa biasa apa yang bisa dibuat sekarang dan apa yang belum. Contoh: "Video diam dengan teks bisa dibuat sekarang. Gerak halus butuh Remotion, yang belum terpasang."
3. Bila kebutuhan pengguna bisa dipenuhi tanpa pemasangan, **jangan menawarkan pemasangan**. Gerak adalah tambahan, bukan syarat.
4. Bila pemasangan memang diperlukan, untuk setiap item di `perlu_persetujuan` sampaikan empat hal sebelum meminta persetujuan:
   - **Apa yang diunduh dan dari mana** (kolom `unduhan`, `perintah`, `folder`).
   - **Biaya atau lisensi** (kolom `lisensi`). Remotion gratis untuk individu dan nonprofit, dan pengguna perlu memastikan entitasnya memenuhi syarat.
   - **Di mana terpasang:** di komputer pengguna atau di lingkungan cloud milikmu. Katakan yang mana.
   - **Cara membatalkan** (kolom `batal`).
5. Minta persetujuan secara eksplisit untuk item itu saja. Persetujuan untuk satu alat tidak berlaku untuk alat lain.
6. Bila pengguna setuju dan kamu bisa menjalankan perintah, jalankan **persis** perintah yang sudah disetujui. Bila tidak bisa, berikan perintahnya agar pengguna menjalankan sendiri.
7. Jalankan `mof lingkungan` lagi dan laporkan hasilnya apa adanya. Uji satu frame sebelum merender panjang.

## Tidak boleh
Memasang diam-diam, memasang "sekalian" alat yang tidak diminta, menghubungkan akun, memakai layanan berbayar, atau mengunduh model besar tanpa persetujuan.

## Catatan Windows
- Taruh `mof-dev` di path pendek (misalnya `C:\mof`). Path penuh ke browser Remotion dibatasi 260 karakter. `mof lingkungan` memberi tahu bila risikonya ada.
- Setelah memasang Node atau FFmpeg, buka terminal baru agar PATH diperbarui.

## Bila pengguna menolak
Lanjutkan dengan yang tersedia (backend ffmpeg) dan katakan apa yang tidak akan tampil. Jangan mendesak.
