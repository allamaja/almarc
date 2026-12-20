# Registri kemampuan produksi

Dari modul produksi, gunakan daftar ini saat perlu memilih metode atau mencari alternatif. Cari nama teknologi yang relevan. Perintah `python -B -m mof lingkungan` dijalankan dari mof-dev dengan interpreter dan izin yang sama seperti proses produksi. Simpan ringkasannya di proyek dan periksa lagi jika mesin, interpreter, PATH, atau izin berubah.

## Memilih metode

Mulai dari perubahan yang harus terlihat atau terdengar agar penonton menangkap pesan. Catat bahan tersedia, durasi, resolusi target, tuntutan revisi dan tenggat. Cocokkan dengan satu metode utama dan satu cadangan dari bagian di bawah. Untuk montage wawancara, mulai dari footage dan audio. Untuk menggambarkan sebuah proses tanpa bahan, coba ilustrasi prosedural. Untuk tipografi kompleks dengan aset SVG, pertimbangkan browser. Beri pengguna alasan kreatif singkat; ia boleh memilih pendekatan lain.

Cek akses file, ruang temporer, waktu sesi dan memori yang diperlukan sebelum render panjang. Di worker kecil, stream frame atau render rentang pendek. Uji satu shot representatif terlebih dahulu, termasuk font, gerak dan ekspor. Jika gagal, catat penyebab, ubah satu asumsi atau pindah ke cadangan. Pakai kembali bukti tes yang masih berlaku. Simpan catatan ringkas alih-alih mengulang seluruh log pada setiap turn.

## FFmpeg

Pilih untuk memotong footage, montage, mixing, encoding dan QC. Perlu ffmpeg, ffprobe serta codec/filter yang sesuai. Filter sederhana cepat direvisi; koreografi banyak objek lebih mudah dibuat dengan kode atau di browser. Fallback: buat storyboard, aset dan handoff bila encoder tidak tersedia. Proses lokal dapat memakai bahan sensitif sesuai izin proyek. Pertimbangkan waktu CPU, ruang hasil dan ketentuan build sebelum mendistribusikan biner. Teruji pada desktop Windows; satu pengguna melaporkan produksi di cloud Linux.

## Python / Pillow

Pilih untuk ilustrasi prosedural, bentuk, diagram atau frame data yang perlu dikontrol per waktu. Python dapat menghasilkan piksel tanpa paket tambahan; Pillow (modul PIL) memudahkan gambar, teks dan komposit raster. Ekspor video memerlukan encoder. Loop Python murni beresolusi besar dapat mahal; alirkan frame atau sederhanakan shot. Fallback: filter FFmpeg atau SVG. Cek izin font/data; minta izin sebelum memasang Pillow. Jalur Python standar dan FFmpeg teruji pada studi kertas Windows. Keberadaan PIL hanya indikasi paket; render Pillow untuk brief tertentu perlu diuji.

## HTML/CSS/SVG + Chromium

Pilih untuk layout adaptif, tipografi, ikon vektor atau diagram berlapis. Perlu browser Chromium yang dapat diluncurkan oleh agen, font lokal, cara mengatur waktu per frame dan encoder untuk video. Field browser membedakan nama yang ditemukan dari uji peluncuran. Coba satu frame halaman lokal dengan aset sendiri dan waktu animasi tetap. Sandbox cloud, font atau timing dapat mengubah hasil. Gunakan profil temporer, hindari URL/aset eksternal tanpa izin. Fallback: Python atau komposisi FFmpeg. Jalur capture kustom adalah kandidat; hasil render adapter Remotion tidak memvalidasi jalur ini.

## Remotion

Pilih adapter ALMARC untuk komposisi foto dengan gerak kamera atau fade teks. Perlu Node, paket lokal, browser yang sesuai dan FFmpeg. Cocok bila deklarasi waktu per frame dan revisi berulang sepadan dengan biaya bundling. Adapter yang diuji menerima foto dan fps bulat. Kode Remotion langsung merupakan proyek kustom dengan kebutuhan reproduksi tersendiri. Fallback: Python untuk gerak atau FFmpeg untuk edit footage. Periksa hak aset, lisensi versi yang dipakai, biaya dan izin unduh. Adapter teruji pada satu konfigurasi desktop Windows.

## HyperFrames

Kandidat untuk komposisi HTML yang dapat dipratinjau dan dirender per frame. Pertimbangkan bila sumber desain sudah berupa elemen web dan tim perlu menyuntingnya lagi. Periksa versi Node, CLI, browser dan encoder yang diperlukan oleh versi proyek. Field hyperframes_di_PATH hanya mencari perintah di PATH; periksa node_modules/.bin pada proyek pilihan bila perlu. Jangan memakai npx untuk sekadar mendeteksi karena dapat mengunduh paket. Uji satu shot lokal sebelum mengandalkan sinkronisasi atau performanya. Fallback: capture browser langsung atau Python. Instalasi, font, aset jarak jauh dan layanan render berbayar membutuhkan tinjauan izin. Belum diuji dalam ALMARC. [Dokumentasi proyek](https://github.com/heygen-com/hyperframes)

## Google Colab

Worker opsional untuk tugas terisolasi yang terhambat memori, akselerator atau waktu CPU lokal. Pilih hanya jika pustaka benar-benar memakai sumber daya tersebut dan waktu transfer sepadan. Periksa runtime aktual: akses GPU, kuota, durasi sesi, paket dan penyimpanan dapat berubah. Simpan versi, input minimum, perintah dan hasil agar bisa dilanjutkan setelah sesi berakhir. Sebelum transfer, minta persetujuan atas berkas, tujuan, akses, retensi dan kemungkinan biaya; hindari mount Drive penuh. Tanpa izin, gunakan sampel sintetis lokal, kurangi resolusi atau serahkan proyek. Belum diuji sebagai worker ALMARC. [FAQ Colab](https://research.google.com/colaboratory/faq.html)

## Catatan lingkungan dan bukti

Gemini Task dengan Helium: pengguna melaporkan satu sesi Linux cloud dengan Python dan FFmpeg tanpa Remotion. Animasi 2D kustom dipilih pengguna dibanding preview placeholder. Versi browser, penggunaan Pillow, jumlah percobaan, waktu setup dan token sesi itu belum tersedia. Nama platform tidak menjadi bukti paket, akses GPU atau izin terhadap berkas.

Untuk produksi berikut, catat lingkungan dan alat yang benar-benar dipakai, alasan pemilihan, detik dari awal setup sampai siap, waktu menuju preview, jumlah percobaan beserta kendala, dan hasil pemeriksaan. Catat token hanya jika ada pengukur, sebut sumber serta cakupannya. Untuk menilai penghematan, bandingkan brief, aset, lingkungan, hasil yang dituju dan titik mulai yang sama.

Uji desktop Windows terpisah: satu pemanggilan lingkungan dari interpreter aktif memerlukan 0,69 detik termasuk startup CLI dan parsing laporan. Chrome ditemukan di lokasi instalasi standar, di luar PATH. Browser tidak diluncurkan. PIL tidak terdeteksi, HyperFrames tidak ditemukan di PATH, dan FFmpeg tersedia setelah direktori instalasinya ditambahkan ke PATH proses. Untuk brief animasi kertas, sumber studi sebelumnya dijalankan ulang dengan Python standar dan FFmpeg. Satu percobaan render, 1,60 detik dari pemanggilan renderer sampai selesai; FFprobe membaca 96 frame pada 360 x 640. Tidak ada instalasi tambahan. Waktu penulisan sumber awal, waktu setup sesi lengkap, konsumsi token dan perbandingan antarmetode tidak diukur.
