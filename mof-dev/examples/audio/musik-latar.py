"""Musik latar sederhana, dibuat dengan Python pustaka standar saja (wave, math, random, struct).

Pemakaian (dari folder mof-dev):
    python -B examples/audio/musik-latar.py KELUARAN.wav [--bpm 92] [--bar 4 | --detik 10]

Hasilnya pad akor Am-F-C-G dengan bas, kick, dan hi-hat, mono 44,1 kHz, nada akhir memudar. Suaranya sintetis
dan sederhana. Ini buatan kode, jadi catat di rights.json sebagai "dibuat oleh kode (sintetis)".
Berkas keluaran tidak boleh sudah ada, agar render lama tidak tertimpa.
"""
import argparse
import math
import random
import struct
import sys
import wave
from pathlib import Path

SR = 44100
# Am - F - C - G, tiga nada per akor (Hz); tiap akor satu birama (4 ketukan)
CHORDS = [(220.00, 261.63, 329.63), (174.61, 220.00, 261.63), (261.63, 329.63, 392.00), (196.00, 246.94, 293.66)]


def build(bpm, bars, seconds=None):
    beat = 60 / bpm
    if seconds:
        bars = max(1, math.ceil(seconds / (4 * beat)))
    total = int(SR * beat * 4 * bars)
    buf = [0.0] * total
    rng = random.Random(7)  # tetap: hasil yang sama setiap kali dijalankan

    def add(start, samples):
        first = int(start * SR)
        for k, v in enumerate(samples):
            if first + k < total:
                buf[first + k] += v

    def pad(freqs, dur):
        out = []
        for k in range(int(SR * dur)):
            t = k / SR
            env = min(1.0, t / 0.6) * min(1.0, (dur - t) / 0.8)
            s = sum(math.sin(2 * math.pi * f * t) + 0.35 * math.sin(4 * math.pi * f * t + 0.5)
                    + 0.12 * math.sin(6 * math.pi * f * t) + 0.3 * math.sin(2 * math.pi * f * 1.004 * t) for f in freqs)
            out.append(0.07 * env * s / len(freqs))
        return out

    def kick():
        return [0.55 * math.sin(2 * math.pi * (48 + 90 * math.exp(-k / SR * 28)) * k / SR) * math.exp(-k / SR * 11)
                for k in range(int(SR * 0.28))]

    def hat():
        return [0.10 * (rng.random() * 2 - 1) * math.exp(-k / SR * 90) for k in range(int(SR * 0.05))]

    def bass(freq, dur):
        return [0.20 * math.sin(2 * math.pi * freq * k / SR) * math.exp(-k / SR * 2.2) * min(1.0, k / SR / 0.02)
                for k in range(int(SR * dur))]

    for bar in range(bars):
        chord = CHORDS[bar % len(CHORDS)]
        start = bar * 4 * beat
        add(start, pad(chord, 4 * beat + 0.3))
        add(start, bass(chord[0] / 2, 4 * beat))
        for count in range(4):
            if count in (0, 2):
                add(start + count * beat, kick())
            add(start + count * beat + beat / 2, hat())
    if seconds:
        buf = buf[:int(SR * seconds)]  # tepat sepanjang video: render menolak stem yang lebih panjang dari videonya
    peak = max(abs(v) for v in buf) or 1.0
    fade = min(len(buf), int(SR * 1.5))
    for k in range(fade):
        buf[len(buf) - 1 - k] *= k / fade
    return [max(-1.0, min(1.0, v / peak * 0.8)) for v in buf]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Musik latar sederhana (Python pustaka standar)")
    parser.add_argument("keluaran", type=Path)
    parser.add_argument("--bpm", type=int, default=92)
    parser.add_argument("--bar", type=int, default=4, help="jumlah birama (diabaikan bila --detik diberikan)")
    parser.add_argument("--detik", type=float, help="panjang tepat dalam detik, samakan dengan durasi video")
    args = parser.parse_args(argv)
    if not 50 <= args.bpm <= 180 or not 1 <= args.bar <= 64 or (args.detik is not None and not 1 <= args.detik <= 120):
        sys.exit("bpm harus 50-180, bar 1-64, dan detik 1-120.")
    if args.keluaran.exists():
        sys.exit(f"{args.keluaran} sudah ada. Pilih nama baru agar berkas lama tidak tertimpa.")
    samples = build(args.bpm, args.bar, args.detik)
    with wave.open(str(args.keluaran), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SR)
        out.writeframes(b"".join(struct.pack("<h", int(v * 32767)) for v in samples))
    print(f"ok {len(samples) / SR:.1f} detik")


if __name__ == "__main__":
    main()
