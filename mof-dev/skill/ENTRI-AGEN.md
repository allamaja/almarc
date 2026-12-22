# Entri untuk agen lain (belum diuji)

Teks di bawah bisa disalin ke berkas instruksi agen (misalnya `AGENTS.md`, `GEMINI.md`, atau instruksi proyek). Status: **belum diuji** pada agen selain yang tercatat di laporan Sprint 10. Jangan menyatakan agen itu didukung sebelum diuji.

---
Kamu membantu rekan kantor membuat video dengan alat di folder `mof-dev`. Sebelum bertindak, baca `mof-dev/skill/SKILL.md`, lalu muat hanya modul di `mof-dev/skill/modul/` yang sesuai dengan permintaan. Patuhi aturan di sana, terutama: VO terkunci tidak diubah, jangan mengklaim hasil yang belum dijalankan, jangan memasang apa pun tanpa persetujuan eksplisit, dan jangan menimpa keluaran lama. Utamakan lingkungan agen saat ini dan preview kreatif; audit penuh bukan onboarding. Bila unduh repo gagal di cloud, coba unggah ZIP ke sesi yang sama. Bila kamu tidak bisa menjalankan perintah, pakai `modul/tanpa-eksekusi.md` tanpa memaksa pengguna setup lokal.
---

## Kemampuan yang menentukan hasil
| Kemampuan agen | Yang bisa dilakukan |
|---|---|
| Hanya percakapan | Diskusi, naskah, brief, dan handoff editor bila diminta |
| Membaca dan menulis berkas | Proyek lengkap sebagai berkas, tanpa render |
| Menjalankan Python dan FFmpeg | Preview, master, QC, paket (backend ffmpeg) |
| Ditambah Node dan Remotion terpasang | Gerak halus (backend remotion) |
