# Catatan hak aset (`rights.json`)

Berkas ini ada di folder proyek, di sebelah `project.json`. Isinya mencatat asal dan izin setiap aset yang dipakai render. `mof` memeriksa **kelengkapan catatan**, bukan keaslian izin. Hasilnya berupa peringatan di laporan render (`warnings`) dan di `HANDOFF.md`. Peringatan tidak menghentikan render.

```json
{
  "versi": 1,
  "aset": {
    "profil/latar1.png": {
      "sumber": "foto dokumentasi kegiatan sendiri",
      "status": "diizinkan",
      "pihak": "penerima-manfaat",
      "persetujuan": "Disetujui tertulis oleh koordinator program, 12 Des 2026",
      "buatan_ai": false,
      "atribusi": "Dok. divisi",
      "sha256": "..."
    }
  }
}
```

## Kunci aset
Path berkas relatif terhadap folder proyek, memakai garis miring, misalnya `profil/latar1.png` atau `vo.wav`. Aset profil yang berada di luar folder proyek memakai `brand:<nama berkas>`. `mof paket` mengubahnya menjadi `profil/<nama berkas>` karena paket menyimpan berkas profil di sana.

## Bidang
| Bidang | Wajib | Isi |
|---|---|---|
| `sumber` | ya | Asal aset: foto sendiri, stok berlisensi, buatan kode, buatan AI, dari klien, dan sebagainya |
| `status` | ya | `diizinkan`, `perlu-tinjauan`, atau `tidak-diizinkan` |
| `pihak` | tidak | `tidak ada`, `dewasa`, `anak`, atau `penerima-manfaat` |
| `persetujuan` | bila `pihak` adalah `anak` atau `penerima-manfaat` | Siapa yang menyetujui dan bagaimana |
| `buatan_ai` | tidak | `true` bila dibuat alat generatif. Cek ketentuan layanan alat itu |
| `atribusi` | tidak | Teks kredit bila diperlukan |
| `sha256` | tidak | Hash berkas saat dicatat. Bila berkas diganti, muncul peringatan agar catatan ditinjau ulang |

## Peringatan
| Kode | Arti |
|---|---|
| `hak-belum-dicatat` | Tidak ada `rights.json` |
| `hak-berkas-rusak` | `rights.json` tidak dapat dibaca |
| `hak-tidak-dicatat` | Aset dipakai tetapi tidak punya entri |
| `hak-status-tidak-dikenal` | Status di luar tiga nilai yang sah |
| `hak-tidak-diizinkan` | Entri bertanda `tidak-diizinkan` |
| `hak-perlu-tinjauan` | Entri bertanda `perlu-tinjauan` |
| `hak-sumber-kosong` | Sumber tidak diisi |
| `hak-persetujuan-kosong` | Aset menampilkan anak atau penerima manfaat tanpa catatan persetujuan |
| `hak-berkas-berubah` | Hash berkas berbeda dari catatan |

## Perintah
`mof baru` membuat `rights.json` untuk aset sintetisnya. `mof compose` menyertakan `warnings` di laporan dan satu baris `PERINGATAN` di stderr, dengan kode keluar 0. Opsi `--ketat` mengubah kode keluar menjadi 2 bila ada peringatan, untuk skrip yang ingin berhenti. Mode yang menolak render ditunda sampai ada pengalaman pemakaian.

## Yang tidak dilakukan
Tidak memeriksa apakah izin benar, tidak membaca isi gambar atau audio, dan tidak menilai kepatutan konten. Untuk materi tentang penerima manfaat, anak, atau klaim keagamaan dan keuangan, tinjauan manusia tetap diperlukan.
