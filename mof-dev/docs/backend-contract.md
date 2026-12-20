# Kontrak backend render · versi 0.1 (draf)

Kontrak ini menjelaskan apa yang harus dipenuhi sebuah backend agar lapisan mof (validasi, QC, audio, alignment, paket, pemulihan) dapat dipakai tanpa diubah. Backend FFmpeg yang ada adalah backend acuan. Kontrak tidak menyebut alat tertentu, sehingga backend lain (misalnya yang memakai Remotion, Canvas, atau Three.js) dapat mengikutinya.

Status: draf 0.1. Belum ada backend kedua. Kontrak mungkin berubah setelah backend kedua dicoba.

## Antarmuka
Sebuah backend adalah objek dengan dua anggota.

- `capabilities`: kamus yang sesuai `schemas/capabilities.schema.json`. Pemanggil memakainya untuk menolak permintaan yang tidak didukung sebelum render.
- `render(project, output, layout, no_music=False, preview=None, brand=None, direction=None) -> dict`
  - `project`: path `project.json`, sesuai `schemas/project.schema.json`. Path aset relatif terhadap folder proyek.
  - `output`: path `.mp4` baru.
  - `layout`: `portrait` atau `landscape`, harus ada di `formats`.
  - `preview`: `None` atau pasangan `(awal, akhir)` dalam frame, awal termasuk dan akhir tidak.
  - `brand` dan `direction`: path profil dan arah visual, diberikan bersama atau tidak sama sekali.
  - Mengembalikan laporan yang sesuai `schemas/render-report.schema.json`.

Antarmuka baris perintah tetap `python -B -m mof compose ...`. Kegagalan dicetak sebagai satu objek JSON `{"error": "..."}` dengan kode keluar 1.

## Aturan
| Kode | Aturan |
|---|---|
| C0 | Mendeklarasikan `capabilities` yang valid. Proyek contoh valid terhadap skema |
| C1 | Laporan render memenuhi skema |
| C2 | Berkas keluaran ada, tepat satu stream video, jumlah frame terdekode sama dengan timeline dan dengan angka di laporan |
| C3 | Ukuran sama dengan `formats[layout]` dan fps sama dengan `fps` proyek |
| C4 | Master dengan VO memuat tepat satu stream audio |
| C5 | Menolak menulis ke berkas yang sudah ada dengan `ValueError`, dan tidak mengubah berkas itu |
| C6 | Determinisme, hanya dituntut bila `capabilities.deterministic` bernilai `true`: dua render dari input yang sama menghasilkan frame terdekode yang identik. Backend yang tidak deterministik harus mendeklarasikan `false`, bukan dipaksa lulus |
| C7 | Preview menghasilkan frame sebanyak `akhir - awal`, melaporkan `frame_range` yang diminta, dan setia secara visual pada frame yang sama di render penuh (PSNR rata-rata minimal 40 dB, termasuk rentang yang melintasi cut). Kesamaan bit tidak dituntut karena codec lossy |
| C8 | Input tidak valid (misalnya celah antar shot) ditolak dengan `ValueError` dan tidak meninggalkan berkas keluaran |
| C9 | Gerak yang jujur. Untuk tiap fitur gerak yang diminta arah visual (`camera-drift`, `caption-fade`): bila dideklarasikan di `capabilities.motion`, frame di dalam shot harus benar-benar berubah (skor gerak di atas ambang, dan backend tidak boleh memperingatkan bahwa ia tidak mendukungnya). Bila tidak dideklarasikan, laporan harus memuat peringatan `fitur-tidak-didukung` untuk fitur itu. Mengabaikan permintaan secara diam-diam adalah pelanggaran |

## Menjalankan uji kepatuhan
```sh
python -B -m mof conformance --backend ffmpeg
```
Kode keluar 0 berarti tanpa pelanggaran. Backend baru didaftarkan di `mof/backend.py` (`BACKENDS`). Uji membutuhkan FFmpeg dan FFprobe untuk membuat input sintetis dan mendekode hasil, apa pun alat render backend itu.

## Backend yang terdaftar
| Backend | Masukan | Gerak | fps | Catatan |
|---|---|---|---|---|
| `ffmpeg` | foto, footage | tidak ada (memperingatkan) | apa saja | Acuan |
| `remotion` | foto | `camera-drift`, `caption-fade` | bilangan bulat | Perlu Node dan `npm install` di `backends/remotion`. Deterministik pada tiga render berturut-turut di satu mesin (berkas identik). Terukur: skor gerak 12,8 untuk drift dan 0,028 untuk fade, dibanding 0,00003 pada gambar diam, dengan ambang 0,01 |

Skor gerak adalah rata-rata selisih absolut antar frame berurutan pada citra abu-abu 96×54. Gambar diam tidak persis nol setelah encoding lossy.

## Batas dan hal yang belum diputuskan
- Laporan master penuh tidak memuat `mode`. Skema membedakan master dari preview lewat ada atau tidaknya `mode` dan `audio`. Versi 0.2 sebaiknya menambahkan `mode: "master"`.
- Kontrak mencakup komposisi foto dan footage dengan teks, overlay kotak, dan dua gerak sederhana (`camera-drift`, `caption-fade`). Transisi antar shot, gerak objek, tipografi bergerak, dan adegan berbasis kode (`code-scene`) belum dijelaskan.
- Karakter (`show_character`) hanya didukung backend FFmpeg. Backend Remotion memberi peringatan `fitur-tidak-didukung`.
- Hasil visual antar backend tidak diharapkan identik (filter warna dan font berbeda). Kontrak menuntut kesetiaan terhadap timeline, bukan kesamaan piksel antar backend.
- Skema memakai subset JSON Schema yang dipahami validator kecil di `mof/conformance.py`, agar produk tetap tanpa dependensi.
- Peringatan (`warnings`) pada laporan bersifat opsional. Backend FFmpeg mengisinya dengan temuan catatan hak aset (`docs/rights.md`). Backend lain boleh melakukan hal yang sama dengan memanggil `mof.rights.check(project, brand)`, tetapi kontrak 0.1 tidak mewajibkannya. Peringatan tidak menghentikan render.
- Preview dinilai lewat kemiripan visual (C7), dan tidak menuntut kesamaan bit dengan render penuh.
