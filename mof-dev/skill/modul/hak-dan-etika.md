# Modul · hak aset dan etika

Alat memeriksa **kelengkapan catatan**, bukan keaslian izin. Peringatan tidak menghentikan render. Jangan menyebut aset atau video "aman" atau "berizin" hanya karena tidak ada peringatan.

## Catatan hak (`rights.json`)
Satu berkas di folder proyek, satu entri per aset (gambar, klip, VO, musik). Kunci: path relatif ke folder proyek, misalnya `profil/latar1.png` atau `vo.wav`.

```json
{"versi": 1, "aset": {
  "klip1.mp4": {"sumber": "rekaman kegiatan sendiri", "status": "diizinkan",
                "pihak": "penerima-manfaat", "persetujuan": "Koordinator program, tertulis, 12 Des 2026",
                "buatan_ai": false, "atribusi": "Dok. divisi"}}}
```

`status`: `diizinkan`, `perlu-tinjauan`, atau `tidak-diizinkan`. `pihak`: `tidak ada`, `dewasa`, `anak`, atau `penerima-manfaat`. Untuk `anak` dan `penerima-manfaat`, `persetujuan` wajib diisi (siapa dan bagaimana). Spesifikasi lengkap ada di `docs/rights.md`.

## Aturan perilaku
- Jangan menandai aset pengguna `diizinkan` atas dugaanmu. Tulis `perlu-tinjauan` sampai pengguna menyatakan izinnya, dan catat kata-katanya.
- Tulisan "foto berizin" di profil brand bukan bukti izin.
- Gambar buatan AI: tandai `buatan_ai: true` dan ingatkan bahwa ketentuan layanan pembuatnya berlaku. Jangan membuat gambar generatif untuk penerima manfaat yang nyata.
- Bila berkas diganti setelah dicatat, muncul `hak-berkas-berubah`: tinjau ulang catatannya.

## Materi sensitif
- **Anak dan penerima manfaat:** jaga martabat. Hindari menampilkan wajah tanpa persetujuan tertulis. Jangan menambahkan nama atau cerita pribadi yang tidak diberikan pengguna.
- **Klaim keagamaan dan keuangan** (hukum, hasil, imbalan, angka donasi): jangan mengarang. Tanyakan sumbernya dan siapa yang memverifikasi. Tandai teks di `caption` yang belum diverifikasi dalam laporan akhir.
- **Angka dan statistik:** hanya yang diberikan atau disebut sumbernya.

## Yang kamu sampaikan
Daftar peringatan `warnings` dari laporan render, dalam bahasa biasa, dan bahwa tinjauan manusia tetap diperlukan sebelum publikasi. Publikasi bukan tugasmu.
