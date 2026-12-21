import argparse
import json
from pathlib import Path
from .doctor import doctor
from .validation import validate


def main():
    parser = argparse.ArgumentParser(description="Periksa kesiapan produksi lokal.")
    sub = parser.add_subparsers(dest="command", required=True)
    env = sub.add_parser("doctor", help="Periksa alat sesuai tugas")
    env.add_argument("--task", choices=["editorial", "video", "remotion"], required=True)
    env.add_argument("--project", type=Path, default=Path.cwd())
    val = sub.add_parser("validate", help="Periksa timeline")
    val.add_argument("timeline")
    val.add_argument("--srt")
    val.add_argument("--profile", choices=["draft", "master"], default="draft")
    onboarding = sub.add_parser("mulai", help="Pilih titik mulai untuk brief baru")
    onboarding.add_argument("jalur", choices=["diskusi", "edit", "animasi"])
    onboarding.add_argument("--brand", type=Path)
    master = sub.add_parser("qc-master", help="Ukur master dan buat lembar inspeksi")
    master.add_argument("media", type=Path)
    master.add_argument("timeline", type=Path)
    master.add_argument("--profile", required=True, choices=["senyap", "bersuara"])
    master.add_argument("--sheet", type=Path)
    mixer = sub.add_parser("mix-audio", help="Gabungkan stem dan ukur MP4 hasil encode")
    mixer.add_argument("video", type=Path)
    mixer.add_argument("output", type=Path)
    mixer.add_argument("--vo", type=Path, required=True)
    for role in ("ambience", "sfx", "music"):
        mixer.add_argument("--" + role, type=Path)
    mixer.add_argument("--lufs", type=float, default=-15)
    mixer.add_argument("--peak", type=float, default=-1)
    aligner = sub.add_parser("align-id", help="Selaraskan kata dalam setiap shot")
    aligner.add_argument("timeline", type=Path)
    evidence = aligner.add_mutually_exclusive_group()
    evidence.add_argument("--words", type=Path)
    evidence.add_argument("--audio", type=Path)
    aligner.add_argument("--cek-naskah", action="store_true", help="Bandingkan teks per shot dengan bukti kata; tandai bagian untuk ditinjau")
    aligner.add_argument("--cue-grafis", type=Path, metavar="JSON_BARU", help="Ekspor cue grafis editable ke berkas JSON baru")
    aligner.add_argument("--model", type=Path)
    aligner.add_argument("--shot", help="ID shot untuk mencari kata")
    aligner.add_argument("--find", help="Cari semua kemunculan token utuh pada shot")
    evaluator = sub.add_parser("score-align", help="Ukur galat terhadap acuan independen")
    evaluator.add_argument("prediction", type=Path)
    evaluator.add_argument("reference", type=Path)
    for cmd in (env, val):
        cmd.add_argument("--json", action="store_true")
    compose = sub.add_parser("compose", help="Render timeline media campuran")
    compose.add_argument("project", type=Path)
    compose.add_argument("output", type=Path)
    compose.add_argument("--format", choices=["portrait","landscape"], required=True)
    compose.add_argument("--no-music", action="store_true")
    compose.add_argument("--brand", type=Path)
    compose.add_argument("--direction", type=Path)
    compose.add_argument("--preview", type=int, nargs=2, metavar=("AWAL","AKHIR"))
    compose.add_argument("--ketat", action="store_true", help="Kode keluar 2 bila ada peringatan hak aset")
    compose.add_argument("--backend", default="ffmpeg", help="Backend render: ffmpeg, remotion, atau auto (dipilih dari arah visual dan lingkungan)")
    fresh = sub.add_parser("baru", help="Buat proyek sintetis siap render")
    fresh.add_argument("folder", type=Path)
    fresh.add_argument("--shot", action="append", help="Teks caption satu shot; ulangi untuk beberapa shot")
    fresh.add_argument("--detik", type=int, default=3, help="Detik per shot")
    fresh.add_argument("--fps", type=int, default=30)
    fresh.add_argument("--tekstur", action="store_true", help="Gambar placeholder bermotif, agar gerak kamera terlihat")
    fresh.add_argument("--intake", type=Path, help="Profil intake merek: profil render dibuat dari sini, bukan profil contoh")
    pack = sub.add_parser("paket", help="Kemas sumber, manifest hash dan HANDOFF.md")
    pack.add_argument("project", type=Path)
    pack.add_argument("out", type=Path)
    pack.add_argument("--brand", type=Path, required=True)
    pack.add_argument("--direction", type=Path, required=True)
    restore = sub.add_parser("pulih", help="Pulihkan paket ke folder baru dan verifikasi hash")
    restore.add_argument("archive", type=Path)
    restore.add_argument("dest", type=Path)
    measure = sub.add_parser("ukur", help="Ukur durasi dan stream berkas media, bandingkan dengan target")
    measure.add_argument("media", type=Path, nargs="+")
    measure.add_argument("--target", help="Durasi target dalam detik")
    measure.add_argument("--jeda", type=float, metavar="MARGIN_DETIK", help="Analisis jeda audio dan usulkan in/out dengan margin, tanpa memotong")
    conf = sub.add_parser("conformance", help="Uji backend render terhadap kontrak 0.1")
    conf.add_argument("--backend", default="ffmpeg")
    sub.add_parser("lingkungan", help="Laporan kemampuan mesin dan langkah pemasangan yang perlu persetujuan (hanya membaca)")
    arah = sub.add_parser("arah", help="Preset arah visual dan saran berbasis aturan")
    arah_sub = arah.add_subparsers(dest="aksi", required=True)
    arah_sub.add_parser("daftar", help="Tampilkan preset")
    arah_pick = arah_sub.add_parser("pilih", help="Sarankan preset dari profil intake")
    arah_pick.add_argument("intake", type=Path)
    arah_pick.add_argument("--simpan", type=Path, help="Tulis preset yang disarankan ke berkas baru")
    profil = sub.add_parser("profil", help="Profil render")
    profil_sub = profil.add_subparsers(dest="aksi", required=True)
    from_intake = profil_sub.add_parser("dari-intake", help="Buat profil render dari profil intake")
    from_intake.add_argument("intake", type=Path)
    from_intake.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.command in ("lingkungan", "arah", "profil"):
        try:
            if args.command == "lingkungan":
                from .lingkungan import laporan
                result = laporan()
            elif args.command == "arah":
                from . import arah as arah_mod
                if args.aksi == "daftar":
                    result = arah_mod.daftar()
                else:
                    result = arah_mod.pilih(args.intake)
                    if args.simpan:
                        result["disimpan"] = arah_mod.simpan(result["rekomendasi"]["preset"], args.simpan)
            else:
                from .profil import dari_intake
                result = dari_intake(args.intake, args.folder)
        except (ValueError, OSError, KeyError, TypeError) as exc:
            print(json.dumps({"error": str(exc)}, ensure_ascii=True))
            return 1
        print(json.dumps(result, indent=2, ensure_ascii=True))
        return 0
    if args.command == "ukur":
        from .ukur import ukur
        try:
            result = ukur(args.media, args.target, args.jeda)
        except (ValueError, OSError, KeyError) as exc:
            print(json.dumps({"error": str(exc)}, ensure_ascii=True))
            return 1
        print(json.dumps(result, indent=2, ensure_ascii=True))
        return 0
    if args.command == "conformance":
        import tempfile
        from . import backend, conformance
        try:
            with tempfile.TemporaryDirectory(prefix="mof-conformance-") as tmp:
                problems = conformance.check(backend.get(args.backend), tmp)
        except (ValueError, OSError) as exc:
            print(json.dumps({"error": str(exc)}, ensure_ascii=True))
            return 1
        print(json.dumps({"backend": args.backend, "contract": backend.CONTRACT_VERSION,
                          "violations": problems}, indent=2, ensure_ascii=True))
        return 1 if problems else 0
    if args.command in ("baru", "paket", "pulih"):
        from zipfile import BadZipFile
        from . import starter
        try:
            if args.command == "baru":
                result = starter.baru(args.folder, args.shot, args.detik, args.fps, args.tekstur, args.intake)
            elif args.command == "paket":
                result = starter.paket(args.project, args.brand, args.direction, args.out)
            else:
                result = starter.pulih(args.archive, args.dest)
        except (ValueError, OSError, KeyError, TypeError, BadZipFile) as exc:
            print(json.dumps({"error": str(exc)}, ensure_ascii=True))
            return 1
        print(json.dumps(result, indent=2, ensure_ascii=True))
        return 2 if result.get("warnings") or result.get("rights_warnings") else 0
    if args.command == "compose":
        from subprocess import TimeoutExpired
        from . import backend
        from .validation import read
        try:
            name, reason = args.backend, None
            if name == "auto":
                style = json.loads(read(args.direction)) if args.direction else {}
                name, reason = backend.pilih(style, json.loads(read(args.project)))
            result = backend.get(name).render(args.project,args.output,args.format,args.no_music,args.preview,
                                              args.brand,args.direction)
            result["backend"] = name
            if reason:
                result["alasan_backend"] = reason
        except (ValueError, OSError, KeyError, TypeError, TimeoutExpired) as exc:
            print(json.dumps({"error":str(exc)}))
            return 1
        print(json.dumps(result,indent=2))
        flagged = result.get("warnings") or []
        if flagged:
            import sys
            rights_n = sum(1 for w in flagged if str(w.get("code", "")).startswith("hak-"))
            parts = []
            if rights_n:
                parts.append(f"{rights_n} catatan hak aset perlu ditinjau")
            if len(flagged) - rights_n:
                parts.append(f"{len(flagged) - rights_n} peringatan lain (misalnya fitur yang tidak didukung backend ini)")
            print("PERINGATAN: " + "; ".join(parts) + " (lihat 'warnings' di laporan).", file=sys.stderr)
            return 2 if args.ketat and rights_n else 0
        return 0
    if args.command in ("align-id", "score-align"):
        from .alignment import align, key, recognize, score
        from .validation import read
        try:
            if args.command == "score-align":
                result = score(json.loads(read(args.prediction)),json.loads(read(args.reference)))
            else:
                if bool(args.audio) != bool(args.model):
                    parser.error("Gunakan --audio dan --model bersama.")
                words = []
                if args.words:
                    source = json.loads(read(args.words))
                    if source["recording_id"] != json.loads(read(args.timeline))["recording_id"]:
                        raise ValueError("Identitas rekaman berbeda.")
                    words = source["words"]
                elif args.audio:
                    words = recognize(args.audio,args.model)
                kind = "local_asr" if args.audio else "provided_words" if args.words else "none"
                result = align(args.timeline, words, kind if args.cek_naskah else None,
                               collect_cues=args.cue_grafis is not None)
                if args.find is not None or args.shot is not None:
                    if not args.find or args.shot not in {b["id"] for b in result["beats"]}:
                        parser.error("Gunakan --find dengan --shot yang ada pada timeline.")
                    result["matches"] = [w for w in result["words"] if w["shot"] == args.shot
                                         and key(w["text"]) == key(args.find)]
                if args.cue_grafis is not None:
                    cues = result.pop("graphic_cues")
                    if args.find is not None:
                        cues = [c for c in cues if c["shot"] == args.shot and key(c["trigger"]) == key(args.find)]
                    payload = dict(recording_id=result["recording_id"], time_unit="seconds", evidence=kind, cues=cues)
                    content = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
                    with args.cue_grafis.open("x", encoding="utf-8") as target:
                        try:
                            target.write(content)
                            target.flush()
                        except OSError:
                            target.close()
                            args.cue_grafis.unlink()
                            raise
                    result["cue_count"] = len(cues)
            print(json.dumps(result,indent=2,ensure_ascii=True))
        except (ImportError, OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
            print(json.dumps({"error": str(exc)}))
            return 1
        return 0
    if args.command == "mix-audio":
        from subprocess import TimeoutExpired
        from .audio import mix
        try:
            stems = {role: getattr(args, role) for role in ("vo", "ambience", "music", "sfx")}
            result = mix(args.video, stems, args.output, args.lufs, args.peak)
        except (OSError, ValueError, KeyError, TimeoutExpired) as exc:
            print(json.dumps({"error": str(exc)}))
            return 1
        print(json.dumps(result, indent=2))
        return 0
    if args.command == "qc-master":
        from .master import inspect
        result = inspect(args.media, args.timeline, args.profile, args.sheet)
        print(json.dumps(result, indent=2, ensure_ascii=True))
        return 1 if result["errors"] else 2 if result["warnings"] else 0
    if args.command == "mulai":
        if args.brand:
            try:
                brand = json.loads(args.brand.read_text(encoding="utf-8-sig"))
                if not isinstance(brand, dict):
                    raise ValueError("Profil harus berupa objek JSON.")
                print(json.dumps(brand, ensure_ascii=True, indent=2))
            except (OSError, ValueError) as exc:
                parser.error(f"Profil tidak dapat dibaca ({exc})")
        print({
            "diskusi": "Siapa yang ingin dijangkau? Pilih sudut kebutuhan audiens atau proses di balik kegiatan. Catat klaim yang perlu diverifikasi.",
            "edit": "Daftar klip dan urutan terkunci. Ukur VO final dan cocokkan dengan durasi target sebelum memotong. Siapkan daftar edit untuk handoff.",
            "animasi": "Apa tujuan dan kanalnya? Mulai dengan satu gambar berlabel agar ide terbaca. Pilih foto atau ilustrasi, lalu uji satu frame.",
        }[args.jalur])
        return 0
    result = (doctor(args.task, args.project) if args.command == "doctor"
              else validate(args.timeline, args.srt, args.profile))
    if args.json:
        print(json.dumps(result, ensure_ascii=True, indent=2))
    elif args.command == "doctor":
        print(f"Perangkat {result['os']}, Python {result['python']}")
        for name, value in result["alat"].items():
            print(name, value["status"], value.get("versi", ""))
        for key in ("paket", "browser", "render"):
            if key in result:
                print(key, result[key])
        print(result["berikutnya"])
    else:
        for key, label in (("errors", "Gagal"), ("warnings", "Peringatan"), ("skipped", "Dilewati")):
            for issue in result[key]:
                print(label, issue["location"], issue["reason"], issue["action"], sep=" | ")
        print("Jumlah kegagalan", len(result["errors"]))
    return int(bool(result.get("errors")))


if __name__ == "__main__":
    raise SystemExit(main())
