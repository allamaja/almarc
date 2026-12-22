# Audio sederhana buatan kode (SFX dan musik latar)

Dipakai bila pengguna tidak punya musik atau efek suara, atau ingin yang sederhana tanpa urusan lisensi pihak ketiga. Hanya butuh FFmpeg (SFX) dan Python pustaka standar (musik). Tanpa pemasangan, tanpa layanan luar. Hasilnya **sintetis dan sederhana** (elektronik atau ambient), bukan instrumen nyata. Musik yang lebih kaya tetap dibawa pengguna sebagai stem `music` (layanan generatif atau pustaka berlisensi). Peringatan jujur: contoh ini diuji dengan pengukuran, bukan dengan telinga, jadi minta pengguna mendengarkan.

## 1. Efek suara dengan FFmpeg saja
Tiga efek pendek. Jalankan dari folder proyek.

```sh
ffmpeg -y -f lavfi -i "sine=f=1800:d=0.06" -af "afade=t=out:st=0.01:d=0.05,volume=0.8" klik.wav
ffmpeg -y -f lavfi -i "anoisesrc=d=0.9:c=pink:a=0.6" -af "bandpass=f=1500:w=1200,afade=t=in:d=0.35,afade=t=out:st=0.4:d=0.5,volume=0.7" whoosh.wav
ffmpeg -y -f lavfi -i "sine=f=880:d=1.2" -af "afade=t=out:st=0.05:d=1.15,aecho=0.8:0.6:120:0.4" ding.wav
```

`klik` untuk ketukan atau sentuhan, `whoosh` untuk gerak atau transisi, `ding` untuk penekanan. Ubah frekuensi (`f=`) dan lama untuk variasi. Bunyikan hanya yang menambah makna.

## 2. Menempatkan efek pada waktu tertentu
`mof` hanya memvalidasi `shots[].sfx[].at` (offset dalam shot); ia tidak merendernya. Susun satu stem `sfx` sendiri: tiap efek digeser dengan `adelay` (milidetik dari **awal video**, bukan awal shot) lalu digabung.

```sh
ffmpeg -y -i klik.wav -i whoosh.wav -i ding.wav -filter_complex "[0]adelay=500|500[a];[1]adelay=2500|2500[b];[2]adelay=5200|5200[c];[a][b][c]amix=inputs=3:normalize=0,apad=whole_dur=10[o]" -map "[o]" -t 10 sfx.wav
```

Ganti 500, 2500, 5200 dengan waktu efek dalam milidetik dan `10` dengan durasi video dalam detik. Stem tidak boleh lebih panjang dari video: `compose` menolaknya.

## 3. Musik latar dengan Python standar
Dari folder `mof-dev`:

```sh
python -B examples/audio/musik-latar.py ../proyek-saya/musik.wav --detik 10
```

`--detik` samakan dengan durasi video (musik dipotong tepat dan memudar di akhir). Pilihan lain: `--bpm` (50–180), atau `--bar` bila tidak memakai `--detik`. Skrip menolak menimpa berkas yang sudah ada, dan hasilnya sama setiap kali dijalankan.

## 4. Memasangnya ke proyek
1. Tambahkan stem ke `project.json`: `"audio": {"vo": "vo.wav", "sfx": "sfx.wav", "music": "musik.wav"}`.
2. Di `profil/profile.json`, ubah `audio_mode` menjadi `mix`. Pada mode `voice` hanya VO yang dicampur; `silent` membuang semuanya.
3. Render seperti biasa dengan `compose`. Musik dan ambience otomatis diturunkan di bawah VO (ducking), dan keluaran dinormalkan ke sekitar −15 LUFS. `--no-music` membuang musik bila perlu.
4. Catat tiap berkas di `rights.json` sebagai buatan kode, bila tidak ingin peringatan `hak-tidak-dicatat`:

```json
"musik.wav": {"sumber": "dibuat oleh kode (sintetis)", "status": "diizinkan", "pihak": "tidak ada", "buatan_ai": false, "atribusi": ""}
```

(`sha256` opsional.) Lakukan hal yang sama untuk `sfx.wav`.

## 5. Memeriksa
`python -B -m mof qc-master hasil.mp4 project.json --profile bersuara`. Peringatan freeze pada gambar diam itu wajar. Pengukuran loudness dan jeda bukan penilaian suara: katakan kepada pengguna bahwa suara belum didengarkan sampai ia memutarnya.

## Batas
- Teruji di Windows 10 dengan Python 3.12 dan FFmpeg 9.1, memakai VO placeholder. Linux, macOS, dan sandbox cloud belum diuji.
- Kualitas dan selera suara tidak dinilai.
- Instrumen nyata, TTS, dan pustaka sampel (pendekatan Lemo-Opuscar) sengaja tidak dimasukkan karena butuh pemasangan besar.
