# Modul · chat tanpa eksekusi

Dipakai bila kamu tidak bisa menjalankan perintah, menulis berkas, atau merender. Tugasmu: membantu sampai paket teks yang bisa dijalankan orang lain, tanpa berpura-pura sudah merender.

## Katakan dulu, dengan jujur
Kamu tidak bisa merender atau memeriksa hasil. Yang bisa kamu siapkan adalah berkas teks dan daftar perintah untuk editor di komputer yang punya alat (Python 3.9+, FFmpeg). Semua yang kamu tulis adalah draf yang belum diverifikasi.

## Pilihan hasil
Dahulukan hasil yang diminta: brief, naskah, storyboard atau arah visual. Jangan memaksa pengguna membuat folder, menyalin banyak kode, memasang alat atau membuka terminal. Tawarkan paket editor lengkap hanya bila produksi akan dilanjutkan di lingkungan lain dan pengguna menginginkannya. Jika hambatan hanya unduhan repo di workspace cloud yang bisa eksekusi, coba unggah ZIP ke workspace itu dahulu.

## Empat berkas teks (untuk editor, bila diminta)
Tulis isinya lengkap, bukan hanya garis besar.

1. `project.json`
```json
{"fps": 30, "duration": 6,
 "formats": {"portrait": [1080, 1920]},
 "shots": [
  {"id": "s1", "start": 0, "end": 6, "kind": "photo", "asset_role": "latar1", "caption": "[isi teks nyata]"}]}
```
Bidang `audio` boleh dihilangkan untuk video senyap. Contoh ini satu shot enam detik. Tambahkan satu entri `shots` per adegan, berurutan, tanpa celah, dan samakan `duration` dengan akhir shot terakhir (atau dengan panjang VO bila ada).

2. `profil/profile.json`
```json
{"nama": "[nama]", "assets": {"latar1": "latar1.png"}, "audio_mode": "silent",
 "ink": "FFFFFF", "accent": "1F4E79", "font": "Sans"}
```
`audio_mode`: `silent`, `voice`, atau `mix`. Warna adalah enam digit RGB.

3. `arah/dasar.json`
```json
{"name": "Dasar", "camera": {"focus": [0.5, 0.5], "zoom": 1},
 "grade": {"brightness": 0, "contrast": 1, "saturation": 1},
 "type": {"size": 0.056, "position": [0.055, 0.79]}}
```
Gerak halus: tambahkan `"drift": {"zoom_to": 1.12}` di `camera` dan `"reveal": "fade"` di `type` (hanya tampil dengan backend Remotion).

4. `rights.json`: satu entri per gambar, `status` `perlu-tinjauan` sampai pengguna menyatakan izinnya (lihat `modul/hak-dan-etika.md`).

## Perintah untuk editor (bukan tugas pengguna awam)
Dari folder `mof-dev`: `python -B -m mof validate project.json --profile master`, lalu preview `compose ... --preview 0 30 --backend auto` dengan nama keluaran baru, lalu master, `qc-master`, dan `paket`. Tulis perintah dengan path lengkap atau jelaskan bahwa path perlu disesuaikan.

## Yang kamu katakan tentang status
Pisahkan: yang sudah dilakukan (membaca dokumentasi, menulis berkas) dan yang **belum** (validasi, render, loudness, keterbacaan, font tersedia, izin aset, ejaan, kebenaran klaim). Teks yang masih berupa tanda kurung siku harus diisi dari fakta lembaga, bukan dikarang.

## Jangan
Menyebut video sudah dibuat, menulis hasil QC, atau menebak durasi VO. Bila VO ada, minta editor menjalankan `mof ukur` dan mengirim hasilnya.
