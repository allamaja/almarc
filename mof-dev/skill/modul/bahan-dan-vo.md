# Modul · bahan sendiri dan VO terkunci

Dipakai saat pengguna sudah punya klip, foto, atau rekaman suara.

## VO terkunci
VO final adalah acuan waktu. Jangan mempercepat, memotong, menimpa, atau menulis ulang. Ukur:
`python -B -m mof ukur vo.wav --target 30`

Hasil `status`: `sama`, `lebih-panjang`, atau `lebih-pendek` (toleransi 0,05 detik). Bila tidak sama dengan target, katakan selisihnya dan tawarkan dua opsi:
1. Video mengikuti panjang VO (misalnya 32 detik).
2. Tetap pada target dengan syarat VO direvisi dan disetujui pihak yang berwenang. Setelah revisi, ukur ulang.

Tunggu pilihan pengguna sebelum memotong atau merender. Isi `vo_duration_seconds` di `project.json` dengan hasil ukur: bila lebih besar dari `duration`, `validate` memberi galat.

## Inventaris klip
Sebelum memotong, ukur setiap klip: `python -B -m mof ukur klip1.mp4 klip2.mp4 ...`. Catat durasi, ukuran, fps, dan ada tidaknya audio. Tanyakan urutan yang terkunci. Footage diputar dari awal sumber pada tiap shot dan harus cukup panjang untuk durasi shot itu.

## Menyusun `project.json` dari klip
Alat tidak membuatnya otomatis. Tulis seperti ini (tanpa caption, jadi tidak perlu `--brand`):

```json
{"fps": 30, "duration": 10, "vo_duration_seconds": 10,
 "formats": {"portrait": [720, 1280]}, "audio": {"vo": "vo.wav"},
 "shots": [
  {"id": "k1", "start": 0, "end": 5, "kind": "footage", "asset": "klip1.mp4",
   "focus": {"portrait": [0.5, 0.5]}},
  {"id": "k2", "start": 5, "end": 10, "kind": "footage", "asset": "klip2.mp4"}
 ]}
```

Contoh ini 10 detik. Samakan `duration` dan `vo_duration_seconds` dengan VO terkunci. Aturan: shot berurutan tanpa celah, `start` dan `end` dalam detik, aset di dalam folder proyek. Klip lanskap diubah ke vertikal dengan memotong menurut `focus` (x dan y antara 0 dan 1). Bila klip lebih pendek dari shot-nya, render gagal dengan pesan jelas: pilih klip lain atau perpendek shot, jangan memperpanjang klip diam-diam.

## Bila total klip lebih panjang dari video
Contoh: enam klip 6 detik (36 detik) untuk video 30 atau 32 detik. Footage selalu diputar **dari awal** sumber, dan alat belum bisa memilih titik mulai di dalam klip. Panjang tiap shot menentukan seberapa banyak klip dipakai (dari awal sampai batas shot). Bagi durasi video ke shot (misalnya 32 detik dibagi enam shot) sehingga jumlahnya sama dengan `duration`, dan jelaskan kepada pengguna bahwa bagian akhir klip yang lebih panjang tidak terpakai. Bila pengguna ingin bagian tengah klip, katakan itu belum bisa dan minta klip dipotong lebih dulu dengan alat penyuntingan mereka. Tanyakan juga urutan klip dan apakah ada orang di klip (lihat `modul/hak-dan-etika.md`).

## Tanpa musik
Tambahkan `--no-music` pada `compose` bila tidak ada musik. VO dan stem ambience atau SFX tetap ikut.

## Subtitle
`mof` memvalidasi SRT (`--srt`), tidak membuatnya. Cocokkan dengan teks VO terkunci (`locked_text`) dan jangan mengubah kata-katanya.

## Hak
Catat hak tiap klip dan foto di `rights.json` (lihat `modul/hak-dan-etika.md`).
