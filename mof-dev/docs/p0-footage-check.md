# Imported footage and audio intent — P0 field check

Starting revision: 0aaa0c442eba88702d2e2d0dd8e5b24e13bddef0. The change routes imported footage, source-sound requests and precise graphics to the existing materials module. No runtime, backend, CLI or schema changes. The ordinary no-assets route has no additional command or intake question.

## Inputs and evidence

Windows 10 build 19045, Python 3.12.10 and FFmpeg/FFprobe 9.1 full. Common setup used an archive of the starting revision and the candidate working copy on the same machine. No package/model installation or external media. Three original 360×640, 24 fps H.264 clips showed moving numerals over flat colors. Clip 1 contained two seconds of locally generated 523 Hz mono tone (48 kHz, lossless ALAC); clip 2 had two seconds of video only; clip 3 had one second of video only. The authorized test brief allowed using their actual lengths. Fixture generation took 1.409 s and was excluded from both arms. File origins and hashes were recorded locally. The fictional fact string was editable text; rendering used a local system font without redistributing its file.

From mof-dev, use python -B -m mof ukur CLIP1 CLIP2 CLIP3 --target 2. Both arms found the missing audio tracks and third clip one second short. Neither ASR nor dialogue QA was appropriate: the signal was a tone, no expected script existed, and script status was **not tested**. Frame checks addressed the image and graphic independently. No listening or normal-speed playback was performed.

The reference FFmpeg path concatenated all three video streams in their original order. The textfile overlay “Kelas Reka | Ruang 04” occupied a dark band near the top. Review of a three-frame contact sheet confirmed the wording, margins and unobstructed central numerals on these clips. No faces, platform interface overlay or real organization were present. Changing 04 to 05 produced a new still in 0.107 s with no new inventory or master render; the revised still was inspected.

- **Silent brief:** mapped video only (-an). The final MP4 had one video stream, 120/120 frames. qc-master with profile senyap reported zero warnings/errors.
- **Keep-source brief:** used explicit audio mapping (-map 0:a:0), padded the two silent clips with silence (apad=whole_dur=5), and encoded losslessly as ALAC. FFprobe and decoded PCM comparison confirmed all original samples in the first two seconds and zero samples' amplitude over the remaining three. qc-master with profile bersuara reported zero errors and a review warning (-22.09 LUFS, -18.06 dBTP, silence 2–5 s). Preserving this test signal took priority over changing its level. Other containers/players and subjective audio quality were not evaluated.
- **Reproduction:** identical SHA-256 per brief over all six independent renders. This shows reproducibility using the same sources/toolchain. Custom packaging and restore were not tested.

## Timing and integration decision

Three runs per arm per brief; order baseline/candidate, candidate/baseline, baseline/candidate. Each run started in a fresh output directory. Identical scripted operator, sources, creative recipe, dimensions, fps and verification criteria. The simple brief reused the original four-second geometric paper animation without user assets. The two edit briefs used the same five-second footage and fact text. Each imported-footage run measured the files; the candidate also rendered a fact-overlay still before the combined preview. The one-time manual contact sheet review and human decision latency are outside the stopwatch. The baseline also delivered a correct output using existing FFmpeg capabilities.

Median seconds. Setup = local environment inspection, ready = time from that point through the first playable MP4, total = setup through output checks (including PCM comparison for keep-source). Independent column medians need not sum.

| Brief | Setup before / after | Ready to preview before / after | Total before / after |
|---|---:|---:|---:|
| No assets, silent animation | 0.619 / 0.471 | 0.670 / 0.729 | 2.358 / 1.373 |
| Footage, intentionally silent | 0.511 / 0.833 | 1.081 / 1.468 | 2.266 / 3.508 |
| Footage, preserve source sound | 0.456 / 0.580 | 0.996 / 1.581 | 2.374 / 4.069 |

Each of 18 runs produced its first preview on the first full render. No unplanned revisions, extra questions or help interventions in this scripted exercise. No-assets preview ranged 0.638–1.296 s before and 0.481–0.736 s after, with identical execution steps. The 0.059 s median increase does not establish a systematic slowdown. For footage, earlier graphic inspection has a visible cost; keep it conditional on precision requirements and reuse an unchanged still when delivering sound variants. There is no general speedup claim. End-to-end agent authoring, token counts, first-time installation and beginner experience were not measured. A human pilot can test whether the guidance reduces rework.

Command sequence: environment report; for imported inputs, ukur; FFmpeg concat and drawtext from the approved text file; ffprobe -show_streams; python -B -m mof qc-master MEDIA TIMELINE --profile senyap or bersuara; FFmpeg decode (-f s16le) for sample comparison. No-assets runs used the existing Python/FFmpeg creative render followed by FFprobe. Full regression command: python -B -m unittest discover -s tests.
Regression result: 78 discovered in 104.750 s, 76 passed, no failures, two optional Remotion tests skipped (dependencies absent in checkout).
